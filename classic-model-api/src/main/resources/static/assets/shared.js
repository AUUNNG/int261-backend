// Resolve relative to this module so servlet context paths also work.
export const APP_BASE = new URL('../', import.meta.url);
export const appUrl = path => new URL(path, APP_BASE);
export const amount = value => value == null || !Number.isFinite(Number(value))
  ? 'Not available'
  : new Intl.NumberFormat('en', { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(Number(value));
export const count = value => new Intl.NumberFormat('en').format(Number(value) || 0);
export function text(parent, selector, value) {
  parent.querySelector(selector).textContent = value == null || value === '' ? 'Not available' : String(value);
}
export class ApiError extends Error {
  constructor(status) {
    super(status === 400 ? 'Please check your filters and try again.'
      : status === 404 ? 'This model could not be found.'
      : 'The catalog is unavailable right now. Please try again.');
    this.status = status;
  }
}
export async function getJson(url, signal) {
  const response = await fetch(url, { signal, headers: { Accept: 'application/json' } });
  if (!response.ok) throw new ApiError(response.status);
  return response.json();
}
export function makeImage(host, product, { eager = false } = {}) {
  host.replaceChildren();
  const fallback = document.createElement('div');
  fallback.className = 'image-placeholder';
  const monogram = document.createElement('span');
  monogram.className = 'placeholder-monogram';
  monogram.textContent = 'CM';
  monogram.setAttribute('aria-hidden', 'true');
  const label = document.createElement('p');
  label.textContent = 'Image not available';
  const code = document.createElement('small');
  code.textContent = product.productCode;
  fallback.append(monogram, label, code);
  fallback.hidden = true;
  const image = document.createElement('img');
  image.className = 'model-photo';
  image.alt = product.productName;
  image.loading = eager ? 'eager' : 'lazy';
  image.decoding = 'async';
  image.addEventListener('error', () => {
    image.hidden = true;
    fallback.hidden = false;
  }, { once: true });
  // imageUrl is an application-relative path returned by our API.
  const path = product.imageUrl || `model-images/${encodeURIComponent(product.productLine)}/${encodeURIComponent(product.productCode)}.jpg`;
  image.src = appUrl(path).href;
  host.append(image, fallback);
}
export function showStatus(title, message = '', { error = false, retry = false } = {}) {
  const status = document.querySelector('#status');
  status.hidden = false;
  status.dataset.kind = error ? 'error' : 'normal';
  text(status, '#status-title', title);
  status.querySelector('#status-message').textContent = message;
  status.querySelector('#retry').hidden = !retry;
}
