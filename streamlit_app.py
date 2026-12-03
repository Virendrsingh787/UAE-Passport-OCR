"""Streamlit adapter for the existing api/static/index.html frontend."""
import base64
import binascii
import json
import logging
import os
import re
import tempfile
import threading
import time
from pathlib import Path

os.environ.setdefault('PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK', 'True')
import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).resolve().parent
MAX_BYTES = 10 * 1024 * 1024
ALLOWED = {'.png', '.jpg', '.jpeg', '.pdf', '.docx'}

st.set_page_config(page_title='UAE Passport | Data Extraction', layout='wide', initial_sidebar_state='collapsed')
st.markdown('''<style>
[data-testid="stHeader"], [data-testid="stToolbar"] {display:none;}
[data-testid="stMainBlockContainer"] {padding:0; max-width:none;}
</style>''', unsafe_allow_html=True)

# Use the Streamlit component message protocol instead of a public FastAPI URL.
BRIDGE = r'''<script>
(() => {
  let pending = null;
  const send = (type, extra = {}) => window.parent.postMessage(
    {isStreamlitMessage: true, type, ...extra}, '*');
  const resize = () => send('streamlit:setFrameHeight', {
    height: Math.max(420, document.body ? document.body.scrollHeight + 12 : 420)
  });
  window.addEventListener('message', event => {
    if (event.source !== window.parent || event.data?.type !== 'streamlit:render') return;
    const reply = event.data.args?.reply;
    if (pending && reply && reply.id === pending.id) {
      const p = pending; pending = null;
      p.resolve({ok: reply.ok, json: async () => reply.body});
    }
    resize();
  });
  window.streamlitExtract = async (form) => {
    if (pending) throw new Error('An extraction is already running.');
    const file = form.get('file');
    const encoded = await new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(String(reader.result).split(',')[1]);
      reader.onerror = reject;
      reader.readAsDataURL(file);
    });
    const id = crypto.randomUUID();
    return new Promise(resolve => {
      pending = {id, resolve};
      send('streamlit:setComponentValue', {value: {id, filename: file.name, data: encoded}, dataType: 'json'});
    });
  };
  window.addEventListener('DOMContentLoaded', () => {
    new ResizeObserver(resize).observe(document.body);
    resize();
  });
  send('streamlit:componentReady', {apiVersion: 1});
})();
</script>'''

@st.cache_resource
def component_directory():
    html = (ROOT / 'api' / 'static' / 'index.html').read_text(encoding='utf-8')
    pattern = r'''fetch\(\s*["']/api/extract["']\s*,\s*\{\s*method:\s*["']POST["']\s*,\s*body:\s*form\s*\}\s*\)'''
    html, count = re.subn(pattern, 'window.streamlitExtract(form)', html)
    if count != 1:
        raise RuntimeError('Expected one /api/extract call in api/static/index.html; check the frontend version.')
    html = html.replace('</head>', BRIDGE + '</head>', 1)
    folder = tempfile.TemporaryDirectory(prefix='passport_component_')
    (Path(folder.name) / 'index.html').write_text(html, encoding='utf-8')
    return folder

@st.cache_resource
def pipeline_lock():
    return threading.Lock()

def process_request(request):
    filename = Path(str(request['filename'])).name
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED:
        raise ValueError('Unsupported file type.')
    encoded = request['data']
    if not isinstance(encoded, str) or len(encoded) > 4 * ((MAX_BYTES + 2) // 3):
        raise ValueError('File exceeds 10 MB.')
    try:
        data = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error):
        raise ValueError('Invalid upload encoding.') from None
    if not data or len(data) > MAX_BYTES:
        raise ValueError('Upload must be between 1 byte and 10 MB.')
    from src.ingestion.file_validator import validate_file
    validate_file(filename, data)
    start = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='passport_upload_') as folder:
        path = Path(folder) / ('document' + suffix)
        path.write_bytes(data)
        with pipeline_lock():
            from src.extraction.passport_pipeline import process_passport
            result = process_passport(str(path))
    response = {'passport_data': result['passport_fields']}
    for key in ('field_validation', 'mrz_data', 'mrz_validation', 'mrz_comparison'):
        response[key] = result[key]
    response['processing_time'] = round(time.perf_counter() - start, 2)
    return json.loads(json.dumps(response, default=str))

st.caption('Public demonstration: use synthetic passport documents only.')
folder = component_directory()
frontend = components.declare_component('passport_frontend', path=folder.name)
request = frontend(reply=st.session_state.get('passport_reply'), key='passport_frontend', default=None)
if isinstance(request, dict) and request.get('id') and request['id'] != st.session_state.get('passport_last_id'):
    st.session_state['passport_last_id'] = request['id']
    try:
        body = process_request(request)
        reply = {'id': request['id'], 'ok': True, 'body': body}
    except Exception:
        logging.exception('Passport processing failed')
        reply = {'id': request['id'], 'ok': False, 'body': {'detail': 'Document processing failed. Check the application logs.'}}
    st.session_state['passport_reply'] = reply
    st.rerun()
