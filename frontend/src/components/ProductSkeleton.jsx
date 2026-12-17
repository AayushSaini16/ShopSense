function ProductSkeleton() {
  return (
    <div
      aria-hidden="true"
      className="overflow-hidden rounded-2xl border
      border-gray-200 bg-white shadow-sm
      motion-safe:animate-pulse"
    >
      <div className="aspect-square w-full bg-gray-200" />

      <div className="space-y-3 p-4">

        <div className="h-3 w-20 rounded bg-gray-200" />

        <div className="h-5 w-full rounded bg-gray-200" />

        <div className="h-5 w-3/4 rounded bg-gray-200" />

        <div className="flex items-center gap-2">

          <div className="h-4 w-16 rounded bg-gray-200" />

          <div className="h-4 w-12 rounded bg-gray-200" />

        </div>

        <div className="h-6 w-24 rounded bg-gray-200" />

        <div className="h-11 w-full rounded-xl bg-gray-200" />

      </div>
    </div>
  );
}

export default ProductSkeleton;