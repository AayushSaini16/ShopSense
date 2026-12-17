import {
  AlertCircle,
  RefreshCw,
} from "lucide-react";


function ProductError({ message, onRetry }) {

  return (
    <div
      role="alert"
      className="flex flex-col items-center
      justify-center text-center py-20 px-6"
    >

      <div className="bg-red-50 p-5 rounded-full mb-5">

        <AlertCircle
          size={48}
          className="text-red-500"
        />

      </div>

      <h3 className="text-2xl font-semibold text-gray-800">
        Unable to load products
      </h3>

      <p className="text-gray-500 mt-3 max-w-md">
        {message}
      </p>

      <button
        type="button"
        onClick={onRetry}
        className="mt-6 flex items-center gap-2
        bg-blue-600 text-white px-6 py-3
        rounded-xl hover:bg-blue-700
        transition cursor-pointer"
      >

        <RefreshCw size={18} />

        Try Again

      </button>

    </div>
  );
}


export default ProductError;