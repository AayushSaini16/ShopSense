import { useMemo, useState } from "react";

import { useSearchParams } from "react-router-dom";
import useDocumentTitle from "../hooks/useDocumentTitle.js";

import {
  SearchX,
  SlidersHorizontal,
  ChevronDown,
} from "lucide-react";

import HeroBanner from "../components/HeroBanner.jsx";
import Categories from "../components/Categories.jsx";
import ProductCard from "../components/ProductCard.jsx";
import FilterSidebar from "../components/FilterSidebar.jsx";

import products from "../data/products.js";

import useDebounce from "../hooks/useDebounce";

import filterProducts from "../utils/filterProducts.js";

import RecentlyViewed from "../components/RecentlyViewed.jsx";

function Home() {

  const [showFilters, setShowFilters] =
  useState(false);

  const [searchParams, setSearchParams] =
    useSearchParams();

  // Read filter information from URL

  const searchQuery =
    searchParams.get("q") || "";

  useDocumentTitle(
  searchQuery.trim()
    ? `Search: ${searchQuery.trim()}`
    : ""
);

  const selectedCategory =
    searchParams.get("category") || "All";

  const minPrice =
    searchParams.get("min") || "";

  const maxPrice =
    searchParams.get("max") || "";

  const minRating =
    Number(searchParams.get("rating")) || 0;

  const minDiscount =
    Number(searchParams.get("discount")) || 0;

  const sortBy =
    searchParams.get("sort") || "default";

  // Debounce search

  const debouncedSearch =
    useDebounce(searchQuery, 400);

  const isSearching =
    searchQuery !== debouncedSearch;

  // Validate price range

  const invalidPriceRange =
    (minPrice !== "" &&
      (!Number.isFinite(Number(minPrice)) ||
        Number(minPrice) < 0)) ||

    (maxPrice !== "" &&
      (!Number.isFinite(Number(maxPrice)) ||
        Number(maxPrice) < 0)) ||

    (minPrice !== "" &&
      maxPrice !== "" &&
      Number(minPrice) > Number(maxPrice));

  // Filter and sort products

  const filteredProducts = useMemo(() => {

    if (invalidPriceRange) {
      return [];
    }

    return filterProducts(products, {

      searchQuery: debouncedSearch,

      selectedCategory,

      minPrice:
        minPrice === "" ? 0 : Number(minPrice),

      maxPrice:
        maxPrice === "" ? Infinity : Number(maxPrice),

      minRating,

      minDiscount,

      sortBy,

    });

  }, [
    debouncedSearch,
    selectedCategory,
    minPrice,
    maxPrice,
    minRating,
    minDiscount,
    sortBy,
    invalidPriceRange,
  ]);

  // Generic filter update function

  function handleFilterChange(key, value) {

    const params =
      new URLSearchParams(searchParams);

    if (
      value === "" ||
      value === "All" ||
      value === "default"
    ) {

      params.delete(key);

    } else {

      params.set(key, String(value));

    }

    setSearchParams(params, {
      replace: key === "min" || key === "max",
    });

  }

  // Category selection

  function handleCategoryChange(category) {

    handleFilterChange("category", category);

  }

  // Clear sidebar filters

  function resetSidebarFilters() {

    const params =
      new URLSearchParams(searchParams);

    params.delete("min");
    params.delete("max");
    params.delete("rating");
    params.delete("discount");

    setSearchParams(params);

  }

  // Clear all filters

  function clearFilters() {

    setSearchParams({});

  }

  return (

    <main>

      {/* Hero Banner */}

      {!searchQuery && <HeroBanner />}

      {/* Categories */}

      <Categories
        selectedCategory={selectedCategory}
        onSelectCategory={handleCategoryChange}
      />

      {/* Main Product Section */}

      <section
        id="products"
        className="max-w-7xl mx-auto px-6 py-8 scroll-mt-32"
      >

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8 items-start">

          {/* Filter Sidebar */}

          {/* Responsive Filter Section */}

<div className="lg:sticky lg:top-28">

  {/* Mobile Filter Button */}

  <button
    type="button"
    onClick={() =>
      setShowFilters((prev) => !prev)
    }
    aria-expanded={showFilters}
    aria-controls="product-filters"
    className="lg:hidden w-full flex items-center justify-between bg-white border border-gray-200 rounded-xl px-5 py-4 cursor-pointer"
  >

    <span className="flex items-center gap-3 font-semibold">

      <SlidersHorizontal size={20} />

      Filters

    </span>

    <ChevronDown
      size={20}
      className={
        showFilters
          ? "rotate-180 transition-transform"
          : "transition-transform"
      }
    />

  </button>


  {/* Filter Sidebar */}

  <div
    id="product-filters"
    className={
      showFilters
        ? "block mt-4 lg:mt-0"
        : "hidden lg:block"
    }
  >

    <FilterSidebar
      minPrice={minPrice}
      maxPrice={maxPrice}
      minRating={minRating}
      minDiscount={minDiscount}
      onFilterChange={handleFilterChange}
      onClearFilters={resetSidebarFilters}
    />

  </div>

</div>

          {/* Product Results */}

          <div className="lg:col-span-3">

            {/* Heading and Sorting */}

            <div className="flex flex-wrap items-center justify-between gap-4 mb-6">

              <div>

                <h2 className="text-2xl font-bold text-gray-900">

                  {searchQuery.trim()
                    ? `Results for "${searchQuery.trim()}"`
                    : selectedCategory === "All"
                      ? "All Products"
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

              {/* Sort Dropdown */}

              <div className="flex flex-wrap items-center gap-3">

                <label
                  htmlFor="sort-products"
                  className="text-sm text-gray-600"
                >
                  Sort by
                </label>

                <select
                  id="sort-products"
                  value={sortBy}
                  onChange={(e) =>
                    handleFilterChange(
                      "sort",
                      e.target.value
                    )
                  }
                  className="bg-white border border-gray-300 rounded-lg px-4 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-500 cursor-pointer"
                >

                  <option value="default">
                    Default
                  </option>

                  <option value="price-asc">
                    Price: Low to High
                  </option>

                  <option value="price-desc">
                    Price: High to Low
                  </option>

                  <option value="rating-desc">
                    Customer Rating
                  </option>

                  <option value="popular">
                    Popularity
                  </option>

                </select>

              </div>

            </div>

            {/* Clear All Filters */}

            {searchParams.toString() !== "" && (

              <div className="mb-5">

                <button
                  onClick={clearFilters}
                  className="text-blue-600 text-sm font-medium hover:underline cursor-pointer"
                >
                  Clear all filters
                </button>

              </div>

            )}

            {/* Invalid Price Range */}

            {invalidPriceRange ? (

              <div className="bg-red-50 text-red-600 p-5 rounded-xl">

                Please enter a valid non-negative price range.

              </div>

            ) : isSearching ? (

              <div className="text-center py-20 text-gray-500">
                Searching products...
              </div>

            ) : filteredProducts.length > 0 ? (

              /* Product Grid */

              <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-6">

                {filteredProducts.map((product) => (

                  <ProductCard
                    key={product.id}
                    product={product}
                  />

                ))}

              </div>

            ) : (

              /* Empty Results */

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
                  Try changing your search or filters.
                </p>

                <button
                  onClick={clearFilters}
                  className="mt-6 bg-blue-600 text-white px-6 py-3 rounded-xl hover:bg-blue-700 cursor-pointer"
                >
                  View All Products
                </button>

              </div>

            )}

          </div>

        </div>

      </section>

      {/* Recently Viewed Products */}

      {searchParams.toString() === "" && (

        <div className="max-w-7xl mx-auto px-6">

          <RecentlyViewed />

        </div>

      )}

    </main>

    

  );
}

export default Home;