import { useState } from "react";

import HeroBanner from "../components/HeroBanner.jsx";
import Categories from "../components/Categories.jsx";
import ProductCard from "../components/ProductCard.jsx";

import products from "../data/products.js";

function Home() {

  const [selectedCategory, setSelectedCategory] =
    useState("All");

  const filteredProducts =
    selectedCategory === "All"
      ? products
      : products.filter(
          (product) =>
            product.category === selectedCategory
        );

  return (
    <main>

      <HeroBanner />

      <Categories
        selectedCategory={selectedCategory}
        onSelectCategory={setSelectedCategory}
      />

      {/* Product Section */}

      <section
        id="products"
        className="max-w-7xl mx-auto px-6 py-8 scroll-mt-24"
      >

        <div className="flex items-center justify-between gap-4 mb-6">

          <h2 className="text-2xl font-bold text-gray-900">
            {selectedCategory === "All"
              ? "Trending Products"
              : selectedCategory}
          </h2>

          <span className="text-sm text-gray-500">
            {filteredProducts.length} products
          </span>

        </div>

        {/* Product Grid */}

        {filteredProducts.length > 0 ? (

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">

            {filteredProducts.map((product) => (

              <ProductCard
                key={product.id}
                product={product}
              />

            ))}

          </div>

        ) : (

          <div className="text-center py-20">

            <h3 className="text-xl font-semibold text-gray-700">
              No products found
            </h3>

            <p className="text-gray-500 mt-2">
              Try selecting another category.
            </p>

            <button
              onClick={() => setSelectedCategory("All")}
              className="mt-5 bg-blue-600 text-white px-6 py-3 rounded-xl hover:bg-blue-700 cursor-pointer"
            >
              View All Products
            </button>

          </div>

        )}

      </section>

    </main>
  );
}

export default Home;