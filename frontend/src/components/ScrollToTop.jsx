import { Sparkles } from "lucide-react";

import ProductCard from "./ProductCard.jsx";

import ProductSkeleton from "./ProductSkeleton.jsx";

import useProducts from "../hooks/useProducts.js";


function RelatedProducts({ currentProduct }) {

  const {
    products,
    loading,
    error,
    retry,
  } = useProducts({

    category: currentProduct.category,

    sortBy: "rating-desc",

    limit: 5,

    page: 1,

    enabled: Boolean(currentProduct.category),

  });


  // Exclude the currently viewed product

  const relatedProducts = products
    .filter(
      (product) => product.id !== currentProduct.id
    )
    .slice(0, 4);


  // Hide section when no recommendations exist

  if (
    !loading &&
    !error &&
    relatedProducts.length === 0
  ) {
    return null;
  }


  return (

    <section className="mt-14">

      <div className="flex items-center gap-3 mb-2">

        <Sparkles
          size={26}
          className="text-blue-600"
        />

        <h2 className="text-2xl font-bold text-gray-900">
          You May Also Like
        </h2>

      </div>


      <p className="text-gray-500 mb-7">
        Explore products related to this item.
      </p>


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

        <div className="bg-white border border-gray-200
        rounded-xl p-6 text-center">

          <p className="text-gray-500">

            Unable to load related products.

          </p>

          <button
            type="button"
            onClick={retry}
            className="mt-3 text-blue-600
            font-medium hover:underline cursor-pointer"
          >

            Try Again

          </button>

        </div>

      ) : (

        <div className="grid grid-cols-1
        sm:grid-cols-2 lg:grid-cols-4 gap-6">

          {relatedProducts.map((product) => (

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

export default RelatedProducts;