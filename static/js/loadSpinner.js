const loader = document.getElementById('loader');
let activeRequests = 0;

export const showLoader = () => {
  activeRequests++;
  loader.classList.remove('d-none');
}

export const hideLoader = () => {
  activeRequests = Math.max(0, activeRequests - 1);
  if (activeRequests === 0) {
    loader.classList.add('d-none');
  }
}

export const withLoader = async (promiseFn) => {
    showLoader();
    try {
        return await promiseFn();
    } finally {
        hideLoader();
    }
}