import { Link } from "react-router-dom";

import { Heart, ArrowLeft } from "lucide-react";

import useShop from "../hooks/useShop";
import ProductCard from "../components/ProductCard.jsx";

import useDocumentTitle from "../hooks/useDocumentTitle.js";

function Wishlist() {

  useDocumentTitle("My Wishlist");

  const { wishlist, wishlistCount } = useShop();

  // Empty wishlist

  if (wishlist.length === 0) {

    return (
      <main className="max-w-7xl mx-auto px-6 py-24">

        <div className="flex flex-col items-center text-center">

          <div className="bg-red-100 p-8 rounded-full mb-6">

            <Heart
              size={64}
              className="text-red-500"
            />

          </div>

          <h1 className="text-3xl font-bold text-gray-900">
            Your wishlist is empty
          </h1>

          <p className="text-gray-500 mt-3 mb-8">
            Save your favourite products by clicking the heart icon.
          </p>

          <Link
            to="/"
            className="bg-blue-600 text-white px-8 py-3 rounded-xl hover:bg-blue-700 transition"
          >
            Explore Products
          </Link>

        </div>

      </main>
    );

  }

  return (
    <main className="max-w-7xl mx-auto px-6 py-10">

      <div className="flex items-center justify-between gap-4 mb-8">

        <h1 className="text-3xl font-bold text-gray-900">
          My Wishlist ({wishlistCount})
        </h1>

        <Link
          to="/"
          className="flex items-center gap-2 text-blue-600 hover:underline"
        >

          <ArrowLeft size={18} />

          Continue Shopping

        </Link>

      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">

        {wishlist.map((product) => (

          <ProductCard
            key={product.id}
            product={product}
          />

        ))}

      </div>

    </main>
  );
}

export default Wishlist;