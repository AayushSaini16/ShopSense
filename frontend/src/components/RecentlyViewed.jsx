import { useEffect, useState } from "react";

import { History } from "lucide-react";

import ProductCard from "./ProductCard.jsx";

import ProductSkeleton from "./ProductSkeleton.jsx";

import {
  getRecentlyViewed,
  clearRecentlyViewed,
} from "../utils/recentlyViewed.js";

import {
  getProductsByIds,
} from "../services/productService.js";


function RecentlyViewed({ currentProductId }) {

  const [history, setHistory] = useState(
    getRecentlyViewed
  );

  const [products, setProducts] = useState([]);

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState(false);

  const [retryCount, setRetryCount] = useState(0);


  useEffect(() => {

    const controller = new AbortController();

    const productIds = [
      ...new Set(
        history
          .map(Number)
          .filter(
            (id) =>
              Number.isSafeInteger(id) &&
              id > 0 &&
              id !== Number(currentProductId)
          )
      ),
    ].slice(0, 20);


    async function fetchRecentProducts() {

      if (productIds.length === 0) {

        setProducts([]);
        setLoading(false);
        setError(false);

        return;

      }

      try {

        setLoading(true);
        setError(false);

        const result = await getProductsByIds(
          productIds,
          controller.signal
        );

        if (controller.signal.aborted) {
          return;
        }

        setProducts(result.slice(0, 4));

      } catch (error) {

        if (controller.signal.aborted) {
          return;
        }

        console.error(
          "Recently viewed products failed:",
          error
        );

        setProducts([]);
        setError(true);

      } finally {

        if (!controller.signal.aborted) {

          setLoading(false);

        }

      }

    }


    fetchRecentProducts();

    return () => {

      controller.abort();

    };

  }, [history, currentProductId, retryCount]);


  // Clear browsing history

  function handleClearHistory() {

    const cleared = clearRecentlyViewed();

    if (cleared) {

      setHistory([]);
      setProducts([]);

    }

  }


  if (
    history.length === 0 ||
    (!loading && !error && products.length === 0)
  ) {

    return null;

  }


  return (

    <section className="mt-14 mb-10">

      <div className="flex flex-wrap items-center
      justify-between gap-4 mb-7">

        <div>

          <div className="flex items-center gap-3">

            <History
              size={26}
              className="text-blue-600"
            />

            <h2 className="text-2xl font-bold text-gray-900">

              Recently Viewed

            </h2>

          </div>

          <p className="text-gray-500 mt-2">

            Continue exploring products you viewed earlier.

          </p>

        </div>


        <button
          type="button"
          onClick={handleClearHistory}
          className="text-blue-600 hover:underline
          text-sm font-medium cursor-pointer"
        >

          Clear History

        </button>

      </div>


      {loading ? (

        <div className="grid grid-cols-1
        sm:grid-cols-2 lg:grid-cols-4 gap-6">

          {Array.from(
            { length: 4 },
            (_, index) => (

              <ProductSkeleton key={index} />

            )
          )}

        </div>

      ) : error ? (

        <div className="text-center py-8">

          <p className="text-gray-500">

            Unable to load your browsing history.

          </p>

          <button
            type="button"
            onClick={() =>
              setRetryCount((previous) => previous + 1)
            }
            className="mt-3 text-blue-600
            font-medium hover:underline cursor-pointer"
          >

            Try Again

          </button>

        </div>

      ) : (

        <div className="grid grid-cols-1
        sm:grid-cols-2 lg:grid-cols-4 gap-6">

          {products.map((product) => (

            <ProductCard
              key={product.id}
              product={product}
            />

          ))}

        </div>

      )}

    </section>

  );

}

export default RecentlyViewed;