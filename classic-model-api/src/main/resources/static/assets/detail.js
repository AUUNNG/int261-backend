import { appUrl, amount, count, text, getJson, makeImage, showStatus } from './shared.js';

const params = new URLSearchParams(location.search);
const productCode = params.get('code')?.trim();
const article = document.querySelector('#detail');
const back = appUrl('index.html');
const listing = params.get('listing');
// Only restore a query string onto our own listing URL, never a redirect URL.
if (listing?.startsWith('?')) back.search = listing;
document.querySelector('#back-link').href = back.href;
async function load() {
  article.hidden = true;
  if (!productCode) {
    showStatus('Choose a model first', 'Return to the collection and select a model to see its details.');
    return;
  }
  showStatus('Loading model…');
  try {
    const product = await getJson(appUrl(`api/products/${encodeURIComponent(productCode)}`));
    document.title = `${product.productName} · Classic Models`;
    text(article, '#detail-name', product.productName);
    text(article, '#detail-line', product.productLine);
    text(article, '#detail-vendor', product.productVendor);
    text(article, '#detail-price', amount(product.buyPrice));
    text(article, '#detail-msrp', amount(product.msrp));
    text(article, '#detail-code', product.productCode);
    text(article, '#image-code', product.productCode);
    text(article, '#detail-scale', product.productScale);
    text(article, '#detail-collection', product.productLine);
    text(article, '#detail-manufacturer', product.productVendor);
    text(article, '#detail-description', product.productDescription || 'No description is available for this model.');
    const stock = article.querySelector('#detail-stock');
    stock.textContent = Number(product.quantityInStock) > 0 ? `${count(product.quantityInStock)} models in stock` : 'Currently out of stock';
    stock.classList.toggle('unavailable', Number(product.quantityInStock) <= 0);
    makeImage(article.querySelector('#detail-image'), product, { eager: true });
    article.hidden = false;
    document.querySelector('#status').hidden = true;
  } catch (error) {
    showStatus(error.status === 404 ? 'Model not found' : 'Unable to load this model',
      error.status ? error.message : 'Check your connection and make sure the catalog server is running.',
      { error: true, retry: error.status !== 404 });
  }
}
document.querySelector('#retry').addEventListener('click', load);
load();
