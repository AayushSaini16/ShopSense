import { useMemo } from "react";

import { Sparkles } from "lucide-react";

import ProductCard from "./ProductCard.jsx";

import products from "../data/products.js";

import getRelatedProducts from "../utils/getRelatedProducts.js";


function RelatedProducts({ currentProduct }) {

  const relatedProducts = useMemo(() => {

    return getRelatedProducts(
      currentProduct,
      products,
      4
    );

  }, [currentProduct]);


  if (relatedProducts.length === 0) {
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

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">

        {relatedProducts.map((product) => (

          <ProductCard
            key={product.id}
            product={product}
          />

        ))}

      </div>

    </section>

  );

}

export default RelatedProducts;