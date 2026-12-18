import { useEffect, useState } from "react";

import { Sparkles } from "lucide-react";

import ProductCard from "./ProductCard.jsx";

import {
  getSimilarProducts,
} from "../services/recommendationService.js";


function RelatedProducts({ currentProduct }) {

  const [result, setResult] = useState(null);

  const productId = currentProduct?.id;


  useEffect(() => {

    if (!productId) {
      return;
    }

    const controller = new AbortController();

    async function loadRecommendations() {

      try {

        const response = await getSimilarProducts(
          productId,
          4,
          controller.signal
        );

        if (!controller.signal.aborted) {

          setResult({
            productId,
            items: response.items,
          });

        }

      } catch (error) {

        if (controller.signal.aborted) {
          return;
        }

        console.warn(
          "Unable to load related products:",
          error.message
        );

        setResult({
          productId,
          items: [],
        });

      }

    }

    loadRecommendations();

    return () => {
      controller.abort();
    };

  }, [productId]);


  if (!productId || result?.productId !== productId) {
    return null;
  }


  if (!result.items.length) {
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

        Discover products similar to this item.

      </p>

      <div
        className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6"
      >

        {result.items.map((product) => (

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