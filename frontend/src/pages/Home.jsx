import { useState } from "react";

import { useSearchParams } from "react-router-dom";

import {
  SearchX,
  SlidersHorizontal,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";

import HeroBanner from "../components/HeroBanner.jsx";
import Categories from "../components/Categories.jsx";
import ProductCard from "../components/ProductCard.jsx";
import FilterSidebar from "../components/FilterSidebar.jsx";
import RecentlyViewed from "../components/RecentlyViewed.jsx";
import ProductSkeleton from "../components/ProductSkeleton.jsx";
import ProductError from "../components/ProductError.jsx";

import useDocumentTitle from "../hooks/useDocumentTitle.js";
import useDebounce from "../hooks/useDebounce.js";
import useProducts from "../hooks/useProducts.js";

import RecommendedForYou from "../components/RecommendedForYou.jsx";


const PRODUCTS_PER_PAGE = 12;


function Home() {

  const [showFilters, setShowFilters] =
    useState(false);

  const [searchParams, setSearchParams] =
    useSearchParams();


  // Read filter information from URL

  const searchQuery =
    searchParams.get("q") || "";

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

  const pageNumber =
    Number(searchParams.get("page"));

  const currentPage =
    Number.isSafeInteger(pageNumber) &&
    pageNumber > 0
      ? pageNumber
      : 1;


  // Dynamic browser title

  useDocumentTitle(
    searchQuery.trim()
      ? `Search: ${searchQuery.trim()}`
      : ""
  );


  // Debounced search

  const debouncedSearch =
    useDebounce(searchQuery, 400);

  const isSearching =
    searchQuery !== debouncedSearch;


  // Validate price filters

  const invalidPriceRange =

    (minPrice !== "" &&
      (!Number.isSafeInteger(Number(minPrice)) ||
        Number(minPrice) < 0)) ||

    (maxPrice !== "" &&
      (!Number.isSafeInteger(Number(maxPrice)) ||
        Number(maxPrice) < 0)) ||

    (minPrice !== "" &&
      maxPrice !== "" &&
      Number(minPrice) > Number(maxPrice));


  // Fetch products from FastAPI

  const {
    products,
    total,
    hasMore,
    loading,
    error,
    retry,
  } = useProducts({

    search: debouncedSearch,

    category: selectedCategory,

    minPrice:
      minPrice === ""
        ? undefined
        : Number(minPrice),

    maxPrice:
      maxPrice === ""
        ? undefined
        : Number(maxPrice),

    minRating,

    minDiscount,

    sortBy,

    page: currentPage,

    limit: PRODUCTS_PER_PAGE,

    enabled: !invalidPriceRange && !isSearching,

  });


  // Calculate total pages

  const totalPages = Math.ceil(
    total / PRODUCTS_PER_PAGE
  );

  const isLoading = loading || isSearching;


  // Generic filter update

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

    // Reset pagination when filters change

    params.delete("page");

    setSearchParams(params, {
      replace: key === "min" || key === "max",
    });

  }


  // Category selection

  function handleCategoryChange(category) {

    handleFilterChange("category", category);

  }


  // Reset sidebar filters

  function resetSidebarFilters() {

    const params =
      new URLSearchParams(searchParams);

    params.delete("min");
    params.delete("max");
    params.delete("rating");
    params.delete("discount");
    params.delete("page");

    setSearchParams(params);

  }


  // Clear all filters

  function clearFilters() {

    setSearchParams({});

  }


  // Pagination navigation

  function handlePageChange(page) {

    if (page < 1 || page > totalPages) {
      return;
    }

    const params =
      new URLSearchParams(searchParams);

    if (page === 1) {

      params.delete("page");

    } else {

      params.set("page", String(page));

    }

    setSearchParams(params);

    document
      .getElementById("products")
      ?.scrollIntoView({
        behavior: "smooth",
        block: "start",
      });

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


      {/* Product Section */}

      <section
        id="products"
        className="max-w-7xl mx-auto px-6 py-8 scroll-mt-32"
      >

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8 items-start">


          {/* Responsive Filter Sidebar */}

          <div className="lg:sticky lg:top-28">

            <button
              type="button"
              onClick={() =>
                setShowFilters((prev) => !prev)
              }
              aria-expanded={showFilters}
              aria-controls="product-filters"
              className="lg:hidden w-full flex items-center
              justify-between bg-white border border-gray-200
              rounded-xl px-5 py-4 cursor-pointer"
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

            <div className="flex flex-wrap items-center
            justify-between gap-4 mb-6">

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

                  {invalidPriceRange
                    ? "Invalid price range"
                    : isSearching
                    ? "Searching..."
                    : loading
                    ? "Loading products..."
                    : error
                    ? "Products unavailable"
                    : `${total} ${
                        total === 1 ? "product" : "products"
                      } found`}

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
                  onChange={(event) =>
                    handleFilterChange(
                      "sort",
                      event.target.value
                    )
                  }
                  className="bg-white border border-gray-300
                  rounded-lg px-4 py-2 text-sm outline-none
                  focus:ring-2 focus:ring-blue-500 cursor-pointer"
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


            {/* Clear Filters */}

            {Array.from(searchParams.keys()).some(
              (key) => key !== "page"
            ) && (

              <div className="mb-5">

                <button
                  type="button"
                  onClick={clearFilters}
                  className="text-blue-600 text-sm
                  font-medium hover:underline cursor-pointer"
                >

                  Clear all filters

                </button>

              </div>

            )}


            {/* Invalid Price Range */}

            {invalidPriceRange ? (

              <div className="bg-red-50 text-red-600
              p-5 rounded-xl">

                Please enter a valid non-negative whole-rupee
                price range.

              </div>


            ) : isLoading ? (


              /* Loading Skeletons */

              <div
                aria-busy="true"
                className="grid grid-cols-1
                sm:grid-cols-2 xl:grid-cols-3 gap-6"
              >

                {Array.from(
                  { length: 6 },
                  (_, index) => (

                    <ProductSkeleton key={index} />

                  )
                )}

              </div>


            ) : error ? (


              /* API Error */

              <ProductError
                message={error}
                onRetry={retry}
              />


            ) : products.length > 0 ? (

              <>

                {/* Product Grid */}

                <div className="grid grid-cols-1
                sm:grid-cols-2 xl:grid-cols-3 gap-6">

                  {products.map((product) => (

                    <ProductCard
                      key={product.id}
                      product={product}
                    />

                  ))}

                </div>


                {/* Pagination */}

                {totalPages > 1 && (

                  <nav
                    aria-label="Product pagination"
                    className="flex flex-wrap items-center
                    justify-center gap-4 mt-12"
                  >

                    <button
                      type="button"
                      disabled={currentPage === 1}
                      onClick={() =>
                        handlePageChange(currentPage - 1)
                      }
                      className="flex items-center gap-2
                      px-4 py-3 bg-white border border-gray-200
                      rounded-xl hover:bg-gray-50
                      disabled:opacity-40
                      disabled:cursor-not-allowed
                      cursor-pointer transition"
                    >

                      <ChevronLeft size={18} />

                      Previous

                    </button>


                    <span
                      aria-current="page"
                      className="text-sm font-medium text-gray-700"
                    >

                      Page {currentPage} of {totalPages}

                    </span>


                    <button
                      type="button"
                      disabled={!hasMore}
                      onClick={() =>
                        handlePageChange(currentPage + 1)
                      }
                      className="flex items-center gap-2
                      px-4 py-3 bg-blue-600 text-white
                      rounded-xl hover:bg-blue-700
                      disabled:opacity-40
                      disabled:cursor-not-allowed
                      cursor-pointer transition"
                    >

                      Next

                      <ChevronRight size={18} />

                    </button>

                  </nav>

                )}

              </>


            ) : total > 0 && currentPage > 1 ? (

              <div className="text-center py-20">

                <p className="text-gray-600">
                  This page is unavailable.
                </p>

                <button
                  type="button"
                  onClick={() => handlePageChange(1)}
                  className="mt-5 bg-blue-600 text-white
                  px-5 py-3 rounded-xl cursor-pointer"
                >

                  Go to first page

                </button>

              </div>


            ) : (


              /* Empty Results */

              <div className="flex flex-col items-center
              text-center py-20">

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
                  type="button"
                  onClick={clearFilters}
                  className="mt-6 bg-blue-600 text-white
                  px-6 py-3 rounded-xl hover:bg-blue-700
                  cursor-pointer"
                >

                  View All Products

                </button>

              </div>

            )}

          </div>

        </div>

      </section>


      {/* Personalized and recently viewed products */}

{searchParams.toString() === "" && (

  <div className="max-w-7xl mx-auto px-6">

    <RecommendedForYou />

    <RecentlyViewed />

  </div>

)}

    </main>

  );

}

export default Home;