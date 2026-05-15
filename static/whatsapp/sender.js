function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop().split(';').shift();
  return '';
}

function setStatus(text, kind) {
  const el = document.getElementById('status');
  el.textContent = text;
  el.classList.remove('status--ok', 'status--error');
  if (kind === 'ok') el.classList.add('status--ok');
  if (kind === 'error') el.classList.add('status--error');
}

function setResult(obj) {
  const el = document.getElementById('result');
  el.textContent = typeof obj === 'string' ? obj : JSON.stringify(obj, null, 2);
}

function setMode(mode) {
  const modes = ['text', 'image', 'pdf'];
  for (const m of modes) {
    const tab = document.querySelector(`.tab[data-mode="${m}"]`);
    const panel = document.getElementById(`panel${m.charAt(0).toUpperCase()}${m.slice(1)}`);
    const active = m === mode;
    if (tab) {
      tab.classList.toggle('tab--active', active);
      tab.setAttribute('aria-selected', active ? 'true' : 'false');
    }
    if (panel) panel.classList.toggle('panel--active', active);
  }
  document.body.dataset.mode = mode;
}

function getMode() {
  return document.body.dataset.mode || 'text';
}

async function sendMessage() {
  const btn = document.getElementById('sendBtn');
  const to = document.getElementById('to').value.trim();
  const mode = getMode();

  if (!to) {
    setStatus('Falta el número destino.', 'error');
    return;
  }

  if (mode === 'text') {
    const body = document.getElementById('body').value.trim();
    if (!body) {
      setStatus('Falta el mensaje.', 'error');
      return;
    }

    btn.disabled = true;
    setStatus('Enviando…', '');
    setResult('(enviando)');

    try {
      const resp = await fetch('/api/send/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': getCookie('csrftoken'),
        },
        body: JSON.stringify({ to, body }),
      });

      const data = await resp.json().catch(() => ({}));
      setResult(data);

      if (resp.ok && data.ok) {
        setStatus('Enviado correctamente.', 'ok');
      } else {
        setStatus('Error al enviar (revisa la respuesta).', 'error');
      }
    } catch (err) {
      setStatus('Fallo de red o servidor.', 'error');
      setResult({ error: String(err) });
    } finally {
      btn.disabled = false;
    }

    return;
  }

  btn.disabled = true;
  setStatus('Enviando…', '');
  setResult('(enviando)');

  try {
    const fd = new FormData();
    fd.append('to', to);

    if (mode === 'image') {
      const file = document.getElementById('imageFile').files[0];
      const caption = document.getElementById('imageCaption').value.trim();
      if (!file) {
        setStatus('Selecciona una imagen.', 'error');
        return;
      }
      fd.append('type', 'image');
      fd.append('caption', caption);
      fd.append('file', file);
    } else {
      const file = document.getElementById('pdfFile').files[0];
      const caption = document.getElementById('pdfCaption').value.trim();
      const filename = document.getElementById('pdfFilename').value.trim();
      if (!file) {
        setStatus('Selecciona un PDF.', 'error');
        return;
      }
      fd.append('type', 'pdf');
      fd.append('caption', caption);
      fd.append('filename', filename);
      fd.append('file', file);
    }

    const resp = await fetch('/api/send-media/', {
      method: 'POST',
      headers: {
        'X-CSRFToken': getCookie('csrftoken'),
      },
      body: fd,
    });

    const data = await resp.json().catch(() => ({}));
    setResult(data);

    if (resp.ok && data.ok) {
      setStatus('Enviado correctamente.', 'ok');
    } else {
      setStatus('Error al enviar (revisa la respuesta).', 'error');
    }
  } catch (err) {
    setStatus('Fallo de red o servidor.', 'error');
    setResult({ error: String(err) });
  } finally {
    btn.disabled = false;
  }
}

document.addEventListener('DOMContentLoaded', () => {
  setMode('text');

  document.querySelectorAll('.tab').forEach((btn) => {
    btn.addEventListener('click', () => setMode(btn.dataset.mode));
  });

  document.getElementById('sendBtn').addEventListener('click', sendMessage);
});
