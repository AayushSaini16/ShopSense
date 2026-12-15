import { useSearchParams } from "react-router-dom";

import { SearchX } from "lucide-react";

import HeroBanner from "../components/HeroBanner.jsx";
import Categories from "../components/Categories.jsx";
import ProductCard from "../components/ProductCard.jsx";

import products from "../data/products.js";

import useDebounce from "../hooks/useDebounce";

import filterProducts from "../utils/filterProducts";

function Home() {

  const [searchParams, setSearchParams] =
    useSearchParams();

  // Read search query from URL

  const searchQuery =
    searchParams.get("q") || "";

  // Read category from URL

  const selectedCategory =
    searchParams.get("category") || "All";

  // Debounce search

  const debouncedSearch =
    useDebounce(searchQuery, 400);

  const isSearching =
    searchQuery !== debouncedSearch;

  // Filter products

  const filteredProducts = filterProducts(
    products,
    debouncedSearch,
    selectedCategory
  );

  // Handle category selection

  function handleCategoryChange(category) {

    const params =
      new URLSearchParams(searchParams);

    if (category === "All") {

      params.delete("category");

    } else {

      params.set("category", category);

    }

    setSearchParams(params);

  }

  // Reset all search parameters

  function clearFilters() {

    setSearchParams({});

  }

  return (

    <main>

      {/* Hero Banner */}

      {!searchQuery && (
        <HeroBanner />
      )}

      {/* Categories */}

      <Categories
        selectedCategory={selectedCategory}
        onSelectCategory={handleCategoryChange}
      />

      {/* Products Section */}

      <section
        id="products"
        className="max-w-7xl mx-auto px-6 py-8 scroll-mt-32"
      >

        <div className="flex flex-wrap items-center justify-between gap-4 mb-6">

          <div>

            <h2 className="text-2xl font-bold text-gray-900">

              {searchQuery.trim()
                ? `Search results for "${searchQuery.trim()}"`
                : selectedCategory === "All"
                  ? "Trending Products"
                  : selectedCategory}

            </h2>

            <p
              aria-live="polite"
              className="text-sm text-gray-500 mt-2"
            >

              {isSearching
                ? "Searching..."
                : `${filteredProducts.length} products found`}

            </p>

          </div>

          {/* Reset Button */}

          {(searchQuery || selectedCategory !== "All") && (

            <button
              onClick={clearFilters}
              className="text-blue-600 hover:text-blue-800 font-medium text-sm cursor-pointer"
            >
              Clear all filters
            </button>

          )}

        </div>

        {/* Product Grid */}

        {isSearching ? (

          <div className="py-20 text-center text-gray-500">
            Searching products...
          </div>

        ) : filteredProducts.length > 0 ? (

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">

            {filteredProducts.map((product) => (

              <ProductCard
                key={product.id}
                product={product}
              />

            ))}

          </div>

        ) : (

          <div className="flex flex-col items-center text-center py-20">

            <div className="bg-gray-100 p-6 rounded-full mb-5">

              <SearchX
                size={52}
                className="text-gray-400"
              />

            </div>

            <h3 className="text-2xl font-semibold text-gray-800">
              No products found
            </h3>

            <p className="text-gray-500 mt-3">
              Try another keyword or change your category.
            </p>

            <button
              onClick={clearFilters}
              className="mt-6 bg-blue-600 text-white px-6 py-3 rounded-xl hover:bg-blue-700 cursor-pointer"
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