// frontend/src/utils/pagination.js

/**
 * Extract an array safely from either a DRF paginated payload ({ results: [...] })
 * or a plain array response.
 */
export const extractResults = (data) => {
  if (Array.isArray(data)) return data;
  if (Array.isArray(data?.results)) return data.results;
  return [];
};

/**
 * Fetch all pages from a DRF PageNumberPagination endpoint via the provided
 * page-fetcher callback `(page) => Promise<AxiosResponse>`.
 */
export const fetchAllPages = async (fetchPage, maxPages = 100) => {
  const firstRes = await fetchPage(1);
  if (Array.isArray(firstRes.data)) {
    return firstRes.data;
  }

  const allItems = [...extractResults(firstRes.data)];
  let hasNext = Boolean(firstRes.data?.next);
  let page = 2;

  while (hasNext && page <= maxPages) {
    const res = await fetchPage(page);
    allItems.push(...extractResults(res.data));
    hasNext = Boolean(res.data?.next);
    page += 1;
  }

  return allItems;
};
