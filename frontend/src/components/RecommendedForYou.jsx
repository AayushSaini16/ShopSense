import { useEffect, useState } from "react";

import {
  Sparkles,
  TrendingUp,
} from "lucide-react";

import ProductCard from "./ProductCard.jsx";

import useAuth from "../hooks/useAuth.js";

import {
  getPersonalizedProducts,
  getPopularProducts,
} from "../services/recommendationService.js";

import {
  subscribeToInteractions,
} from "../services/interactionService.js";


function RecommendationList({ userId }) {

  const [result, setResult] = useState(null);


  useEffect(() => {

    let controller;

    let refreshTimer;

    let disposed = false;


    async function loadRecommendations() {

      controller?.abort();

      const request = new AbortController();

      controller = request;

      try {

        const response = userId

          ? await getPersonalizedProducts(
              8,
              request.signal
            )

          : await getPopularProducts(
              8,
              request.signal
            );

        if (!disposed && !request.signal.aborted) {

          setResult(response);

        }

      } catch (error) {

        if (disposed || request.signal.aborted) {
          return;
        }

        console.warn(
          "Unable to load recommendations:",
          error.message
        );

        // Fall back to publicly available products

        if (userId) {

          try {

            const fallback = await getPopularProducts(
              8,
              request.signal
            );

            if (!disposed && !request.signal.aborted) {

              setResult(fallback);

            }

            return;

          } catch {

            if (disposed || request.signal.aborted) {
              return;
            }

          }

        }

        setResult({
          strategy: "unavailable",
          items: [],
        });

      }

    }


    loadRecommendations();


    // Refresh after successful customer interactions

    function scheduleRefresh() {

      if (!userId) {
        return;
      }

      clearTimeout(refreshTimer);

      refreshTimer = setTimeout(
        loadRecommendations,
        500
      );

    }


    const unsubscribe = subscribeToInteractions(
      scheduleRefresh
    );


    return () => {

      disposed = true;

      controller?.abort();

      clearTimeout(refreshTimer);

      unsubscribe();

    };

  }, [userId]);


  // Loading skeleton

  if (!result) {

    return (

      <section
        className="mt-14"
        aria-label="Loading recommendations"
        aria-busy="true"
      >

        <div
          className="h-8 w-64 bg-gray-200 rounded-lg animate-pulse mb-6"
        />

        <div
          className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6"
        >

          {Array.from({ length: 4 }).map((_, index) => (

            <div
              key={index}
              className="h-80 bg-gray-200 rounded-2xl animate-pulse"
            />

          ))}

        </div>

      </section>

    );

  }


  if (!result.items?.length) {
    return null;
  }


  const personalized =
    result.strategy === "weighted_content_based" ||
    result.strategy === "hybrid";


  return (

    <section className="mt-14 mb-12">

      <div
        className="flex items-center gap-3 mb-2"
      >

        <div
          className="p-2.5 rounded-xl bg-blue-50 text-blue-600"
        >

          {personalized ? (

            <Sparkles size={25} />

          ) : (

            <TrendingUp size={25} />

          )}

        </div>

        <h2
          className="text-2xl md:text-3xl font-bold text-gray-900"
        >

          {personalized
            ? "Recommended For You"
            : "Popular Products"}

        </h2>

      </div>


      <p className="text-gray-500 mb-7">

        {personalized

          ? "Based on your browsing activity and shopping preferences."

          : "Explore some of our most popular products."}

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


function RecommendedForYou() {

  const {
    user,
    loading,
  } = useAuth();


  if (loading) {
    return null;
  }


  return (

    <RecommendationList
      key={user?.id ?? "guest"}
      userId={user?.id ?? null}
    />

  );

}


export default RecommendedForYou;