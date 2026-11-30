import { appUrl, amount, count, text, getJson, makeImage, showStatus } from './shared.js';

const form = document.querySelector('#filters');
const grid = document.querySelector('#products');
const pagination = document.querySelector('#pagination');
const sort = document.querySelector('#sort');
const size = document.querySelector('#size');
const filterNames = ['keyword', 'productLine', 'minPrice', 'maxPrice', 'minStock'];
let state;
let appliedFilters;
let currentRequest;

function restoreState() {
  const params = new URLSearchParams(location.search);
  for (const name of filterNames) form.elements[name].value = params.get(name) || '';
  appliedFilters = Object.fromEntries(filterNames.map(name => [name, form.elements[name].value.trim()]));
  const sortValue = `${params.get('sortBy') || 'productName'}:${params.get('direction') || 'asc'}`;
  sort.value = [...sort.options].some(option => option.value === sortValue) ? sortValue : 'productName:asc';
  size.value = ['12', '24', '48'].includes(params.get('size')) ? params.get('size') : '12';
  const requestedPage = Number(params.get('page') || 0);
  state = { page: Number.isSafeInteger(requestedPage) && requestedPage >= 0 ? requestedPage : 0 };
  form.elements.maxPrice.setCustomValidity('');
}
function searchParams() {
  const params = new URLSearchParams();
  for (const name of filterNames) {
    const value = appliedFilters[name];
    if (value !== '') params.set(name, value);
  }
  const [sortBy, direction] = sort.value.split(':');
  params.set('sortBy', sortBy);
  params.set('direction', direction);
  params.set('page', String(state.page));
  params.set('size', size.value);
  return params;
}
function updateLocation(replace = false) {
  const url = new URL(location.href);
  url.search = searchParams().toString();
  if (url.href !== location.href) history[replace ? 'replaceState' : 'pushState'](null, '', url);
}
function validate() {
  const min = form.elements.minPrice;
  const max = form.elements.maxPrice;
  max.setCustomValidity(min.value !== '' && max.value !== '' && Number(min.value) > Number(max.value)
    ? 'Maximum price must be greater than or equal to minimum price.' : '');
  return form.reportValidity();
}
function renderProduct(product) {
  const fragment = document.querySelector('#product-template').content.cloneNode(true);
  const link = fragment.querySelector('.product-link');
  const url = appUrl('product.html');
  url.searchParams.set('code', product.productCode);
  url.searchParams.set('listing', location.search);
  link.href = url.href;
  link.setAttribute('aria-label', `View ${product.productName}`);
  makeImage(fragment.querySelector('.product-image'), product);
  text(fragment, '.product-line', product.productLine);
  text(fragment, '.product-code', product.productCode);
  text(fragment, '.product-name', product.productName);
  text(fragment, '.product-vendor', product.productVendor);
  text(fragment, '.product-price', amount(product.buyPrice));
  const stock = fragment.querySelector('.availability');
  stock.textContent = Number(product.quantityInStock) > 0 ? `${count(product.quantityInStock)} in stock` : 'Out of stock';
  stock.classList.toggle('unavailable', Number(product.quantityInStock) <= 0);
  return fragment;
}
async function load() {
  currentRequest?.abort();
  const request = new AbortController();
  currentRequest = request;
  grid.replaceChildren();
  grid.setAttribute('aria-busy', 'true');
  pagination.hidden = true;
  document.querySelector('#result-count').textContent = 'Loading the collection…';
  showStatus('Loading models…', 'Finding the details that matter.');
  const url = appUrl('api/products');
  url.search = searchParams().toString();
  try {
    const page = await getJson(url, request.signal);
    if (request.signal.aborted) return;
    if (!Array.isArray(page.content) || !Number.isInteger(page.totalPages)) throw new Error('Invalid catalog response');
    // A saved URL may point past the last page after data or filters change.
    if (page.totalPages > 0 && state.page >= page.totalPages) {
      state.page = page.totalPages - 1;
      updateLocation(true);
      return load();
    }
    text(document, '#results-heading', appliedFilters.productLine || 'All models');
    document.querySelector('#result-count').textContent = `${count(page.totalElements)} ${page.totalElements === 1 ? 'model' : 'models'} found`;
    for (const product of page.content) grid.append(renderProduct(product));
    if (page.content.length === 0) {
      showStatus('No models found', 'Try another keyword or reset the filters to explore the full collection.');
    } else {
      document.querySelector('#status').hidden = true;
    }
    pagination.hidden = page.totalPages <= 1;
    document.querySelector('#page-label').textContent = `Page ${page.page + 1} of ${page.totalPages}`;
    document.querySelector('#previous').disabled = page.page <= 0;
    document.querySelector('#next').disabled = page.page + 1 >= page.totalPages;
  } catch (error) {
    if (request.signal.aborted) return;
    document.querySelector('#result-count').textContent = 'The collection could not be loaded';
    showStatus('Unable to load models', error.status ? error.message : 'Check your connection and make sure the catalog server is running.', { error: true, retry: true });
  } finally {
    if (currentRequest === request) grid.setAttribute('aria-busy', 'false');
  }
}
function apply() {
  if (!validate()) return;
  appliedFilters = Object.fromEntries(filterNames.map(name => [name, form.elements[name].value.trim()]));
  state.page = 0;
  updateLocation();
  load();
}
form.addEventListener('submit', event => { event.preventDefault(); apply(); });
for (const name of ['minPrice', 'maxPrice']) form.elements[name].addEventListener('input', () => form.elements.maxPrice.setCustomValidity(''));
sort.addEventListener('change', apply);
size.addEventListener('change', apply);
document.querySelector('#reset').addEventListener('click', () => {
  form.reset();
  form.elements.maxPrice.setCustomValidity('');
  sort.value = 'productName:asc';
  size.value = '12';
  apply();
});
function changePage(change) {
  state.page = Math.max(0, state.page + change);
  updateLocation();
  load();
  document.querySelector('#results-heading').scrollIntoView({ block: 'start' });
}
document.querySelector('#previous').addEventListener('click', () => changePage(-1));
document.querySelector('#next').addEventListener('click', () => changePage(1));
document.querySelector('#retry').addEventListener('click', load);
window.addEventListener('popstate', () => { restoreState(); load(); });
restoreState();
load();
