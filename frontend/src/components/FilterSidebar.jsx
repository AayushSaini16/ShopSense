import { SlidersHorizontal, Star } from "lucide-react";

function FilterSidebar({
  minPrice,
  maxPrice,
  minRating,
  minDiscount,
  onFilterChange,
  onClearFilters,
}) {

  const ratingOptions = [4.5, 4, 3, 2];

  const discountOptions = [10, 20, 30, 40, 50];

  return (

    <aside className="bg-white border border-gray-200 rounded-2xl p-6 lg:sticky lg:top-28">

      {/* Filter Heading */}

      <div className="flex items-center justify-between mb-6">

        <div className="flex items-center gap-2">

          <SlidersHorizontal size={20} />

          <h2 className="text-lg font-bold text-gray-900">
            Filters
          </h2>

        </div>

        <button
          type="button"
          onClick={onClearFilters}
          className="text-sm text-blue-600 hover:underline cursor-pointer"
        >
          Reset
        </button>

      </div>

      {/* Price Range */}

      <div className="mb-6">

        <h3 className="font-semibold text-gray-900 mb-4">
          Price Range
        </h3>

        <div className="grid grid-cols-2 gap-3">

          <div>

            <label
              htmlFor="min-price"
              className="text-xs text-gray-500"
            >
              Min (₹)
            </label>

            <input
              id="min-price"
              type="number"
              min="0"
              placeholder="0"
              value={minPrice}
              onChange={(e) =>
                onFilterChange("min", e.target.value)
              }
              className="w-full mt-1 border border-gray-300 rounded-lg px-3 py-2 outline-none focus:ring-2 focus:ring-blue-500"
            />

          </div>

          <div>

            <label
              htmlFor="max-price"
              className="text-xs text-gray-500"
            >
              Max (₹)
            </label>

            <input
              id="max-price"
              type="number"
              min="0"
              placeholder="Any"
              value={maxPrice}
              onChange={(e) =>
                onFilterChange("max", e.target.value)
              }
              className="w-full mt-1 border border-gray-300 rounded-lg px-3 py-2 outline-none focus:ring-2 focus:ring-blue-500"
            />

          </div>

        </div>

        {minPrice !== "" &&
          maxPrice !== "" &&
          Number(minPrice) > Number(maxPrice) && (

            <p className="text-red-500 text-sm mt-3">
              Minimum price cannot exceed maximum price.
            </p>

          )}

      </div>

      <div className="border-t border-gray-200 my-6" />

      {/* Customer Rating */}

      <fieldset>

        <legend className="font-semibold text-gray-900 mb-4">
          Customer Rating
        </legend>

        <div className="space-y-3">

          <label className="flex items-center gap-3 cursor-pointer">

            <input
              type="radio"
              name="rating"
              checked={minRating === 0}
              onChange={() =>
                onFilterChange("rating", "")
              }
              className="accent-blue-600"
            />

            <span className="text-sm text-gray-700">
              All ratings
            </span>

          </label>

          {ratingOptions.map((rating) => (

            <label
              key={rating}
              className="flex items-center gap-3 cursor-pointer"
            >

              <input
                type="radio"
                name="rating"
                checked={minRating === rating}
                onChange={() =>
                  onFilterChange("rating", rating)
                }
                className="accent-blue-600"
              />

              <span className="flex items-center gap-1 text-sm text-gray-700">

                {rating}

                <Star
                  size={15}
                  className="text-yellow-500 fill-yellow-500"
                />

                & above

              </span>

            </label>

          ))}

        </div>

      </fieldset>

      <div className="border-t border-gray-200 my-6" />

      {/* Discount */}

      <fieldset>

        <legend className="font-semibold text-gray-900 mb-4">
          Discount
        </legend>

        <div className="space-y-3">

          <label className="flex items-center gap-3 cursor-pointer">

            <input
              type="radio"
              name="discount"
              checked={minDiscount === 0}
              onChange={() =>
                onFilterChange("discount", "")
              }
              className="accent-blue-600"
            />

            <span className="text-sm text-gray-700">
              All discounts
            </span>

          </label>

          {discountOptions.map((discount) => (

            <label
              key={discount}
              className="flex items-center gap-3 cursor-pointer"
            >

              <input
                type="radio"
                name="discount"
                checked={minDiscount === discount}
                onChange={() =>
                  onFilterChange("discount", discount)
                }
                className="accent-blue-600"
              />

              <span className="text-sm text-gray-700">
                {discount}% or more
              </span>

            </label>

          ))}

        </div>

      </fieldset>

    </aside>

  );
}

export default FilterSidebar;