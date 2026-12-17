function ProductDetailsSkeleton() {
  return (
    <main
      aria-busy="true"
      aria-label="Loading product details"
      className="max-w-7xl mx-auto px-6 py-10"
    >
      <div className="motion-safe:animate-pulse">

        <div className="h-5 w-40 bg-gray-200 rounded mb-8" />

        <div className="bg-white rounded-3xl border
        border-gray-200 p-6 lg:p-10">

          <div className="grid grid-cols-1
          lg:grid-cols-2 gap-12">

            {/* Product Image */}

            <div className="aspect-square bg-gray-200
            rounded-2xl" />

            {/* Product Information */}

            <div className="space-y-6">

              <div className="h-6 w-28 bg-gray-200 rounded" />

              <div className="h-5 w-24 bg-gray-200 rounded" />

              <div className="h-10 w-full bg-gray-200 rounded" />

              <div className="h-10 w-3/4 bg-gray-200 rounded" />

              <div className="h-6 w-40 bg-gray-200 rounded" />

              <div className="h-12 w-48 bg-gray-200 rounded" />

              <div className="space-y-3">

                <div className="h-4 w-full bg-gray-200 rounded" />

                <div className="h-4 w-full bg-gray-200 rounded" />

                <div className="h-4 w-2/3 bg-gray-200 rounded" />

              </div>

              <div className="h-12 w-36 bg-gray-200 rounded-xl" />

              <div className="grid grid-cols-2 gap-4">

                <div className="h-14 bg-gray-200 rounded-xl" />

                <div className="h-14 bg-gray-200 rounded-xl" />

              </div>

            </div>

          </div>

        </div>

      </div>

    </main>
  );
}

export default ProductDetailsSkeleton;