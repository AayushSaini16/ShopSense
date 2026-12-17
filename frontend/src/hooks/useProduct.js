import { useEffect, useState } from "react";

import {
  getProductById,
} from "../services/productService";


function useProduct(productId) {

  const [result, setResult] = useState({
    id: null,
    product: null,
    loading: true,
    error: null,
    notFound: false,
  });

  const [retryCount, setRetryCount] = useState(0);

  const id = Number(productId);

  const validId =
    Number.isSafeInteger(id) && id > 0;


  useEffect(() => {

    if (!validId) {
      return;
    }

    const controller = new AbortController();

    async function fetchProduct() {

      setResult({
        id,
        product: null,
        loading: true,
        error: null,
        notFound: false,
      });

      try {

        const product = await getProductById(
          id,
          controller.signal
        );

        if (controller.signal.aborted) {
          return;
        }

        setResult({
          id,
          product,
          loading: false,
          error: null,
          notFound: false,
        });

      } catch (error) {

        if (controller.signal.aborted) {
          return;
        }

        const notFound = error.status === 404;

        setResult({
          id,
          product: null,
          loading: false,
          error: notFound
            ? null
            : "Unable to load product details.",
          notFound,
        });
      }
    }

    fetchProduct();

    return () => {
      controller.abort();
    };

  }, [id, validId, retryCount]);


  function retry() {

    setRetryCount(
      (previous) => previous + 1
    );

  }


  if (!validId) {

    return {
      product: null,
      loading: false,
      error: null,
      notFound: true,
      retry,
    };

  }


  if (result.id !== id) {

    return {
      product: null,
      loading: true,
      error: null,
      notFound: false,
      retry,
    };

  }


  return {
    product: result.product,
    loading: result.loading,
    error: result.error,
    notFound: result.notFound,
    retry,
  };

}


export default useProduct;