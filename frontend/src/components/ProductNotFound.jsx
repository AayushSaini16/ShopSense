import { Link } from "react-router-dom";

import {
  PackageX,
  ArrowLeft,
} from "lucide-react";


function ProductNotFound() {

  return (

    <main className="max-w-7xl mx-auto px-6">

      <div className="flex flex-col items-center
      justify-center text-center min-h-[65vh]">

        <div className="bg-blue-50 rounded-full p-7 mb-6">

          <PackageX
            size={64}
            className="text-blue-600"
          />

        </div>

        <p className="text-blue-600 font-semibold mb-3">
          404
        </p>

        <h1 className="text-3xl font-bold text-gray-900">
          Product not found
        </h1>

        <p className="text-gray-500 mt-4 max-w-md">

          This product may have been removed or
          is no longer available.

        </p>

        <Link
          to="/"
          className="mt-8 flex items-center gap-2
          bg-blue-600 text-white px-6 py-3
          rounded-xl hover:bg-blue-700 transition"
        >

          <ArrowLeft size={18} />

          Browse Products

        </Link>

      </div>

    </main>

  );

}

export default ProductNotFound;