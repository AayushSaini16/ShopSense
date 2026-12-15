import { useState } from "react";

import { History } from "lucide-react";

import ProductCard from "./ProductCard.jsx";

import products from "../data/products.js";

import {
  getRecentlyViewed,
  clearRecentlyViewed,
} from "../utils/recentlyViewed.js";


function RecentlyViewed({ currentProductId }) {

  const [history, setHistory] = useState(
    getRecentlyViewed
  );

  const recentProducts = history

    .filter((id) => id !== currentProductId)

    .map((id) =>
      products.find((product) => product.id === id)
    )

    .filter(Boolean)

    .slice(0, 4);


  function handleClearHistory() {

    const cleared = clearRecentlyViewed();

    if (cleared) {
      setHistory([]);
    }

  }


  if (recentProducts.length === 0) {
    return null;
  }


  return (

    <section className="mt-14 mb-10">

      <div className="flex flex-wrap items-center justify-between gap-4 mb-7">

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
          className="text-blue-600 hover:underline text-sm font-medium cursor-pointer"
        >

          Clear History

        </button>

      </div>


      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">

        {recentProducts.map((product) => (

          <ProductCard
            key={product.id}
            product={product}
          />

        ))}

      </div>

    </section>

  );

}

export default RecentlyViewed;