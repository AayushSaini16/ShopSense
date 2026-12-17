import { useEffect, useState } from "react";

import { getProducts } from "../services/productService";


function useProducts({
  search = "",
  category = "All",
  minPrice,
  maxPrice,
  minRating = 0,
  minDiscount = 0,
  sortBy = "default",
  page = 1,
  limit = 12,
  enabled = true,
} = {}) {

  const [result, setResult] = useState({
    products: [],
    total: 0,
    hasMore: false,
    loading: true,
    error: null,
  });

  const [retryCount, setRetryCount] = useState(0);


  useEffect(() => {

    if (!enabled) {
      return;
    }

    const controller = new AbortController();


    async function fetchProducts() {

      setResult({
        products: [],
        total: 0,
        hasMore: false,
        loading: true,
        error: null,
      });

      try {

        const offset = (page - 1) * limit;

        const response = await getProducts({
          search,
          category,
          minPrice,
          maxPrice,
          minRating,
          minDiscount,
          sortBy,
          limit,
          offset,
          signal: controller.signal,
        });

        if (controller.signal.aborted) {
          return;
        }

        setResult({
          products: response.items,
          total: response.total,
          hasMore: response.has_more,
          loading: false,
          error: null,
        });

      } catch (error) {

        if (controller.signal.aborted) {
          return;
        }

        console.error(
          "Product fetch failed:",
          error
        );

        setResult({
          products: [],
          total: 0,
          hasMore: false,
          loading: false,
          error:
            error.name === "ApiError"
              ? error.message
              : "Unable to load products. Please try again.",
        });
      }
    }

    fetchProducts();

    return () => {
      controller.abort();
    };

  }, [
    search,
    category,
    minPrice,
    maxPrice,
    minRating,
    minDiscount,
    sortBy,
    page,
    limit,
    enabled,
    retryCount,
  ]);


  function retry() {
    setRetryCount((previous) => previous + 1);
  }


  return {
    products: enabled ? result.products : [],
    total: enabled ? result.total : 0,
    hasMore: enabled && result.hasMore,
    loading: enabled && result.loading,
    error: enabled ? result.error : null,
    retry,
  };
}


export default useProducts;