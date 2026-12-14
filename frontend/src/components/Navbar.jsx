import {
  Search,
  ShoppingCart,
  Heart,
  User,
} from "lucide-react";

import useShop from "../hooks/useShop";

function Navbar() {

  const { cartCount, wishlistCount } = useShop();

  return (
    <header className="bg-white border-b border-gray-200 sticky top-0 z-50">

      <div className="max-w-7xl mx-auto px-6 py-4">

        <div className="flex items-center justify-between gap-6">

          {/* Logo */}

          <div className="text-3xl font-bold tracking-tight">

            <span className="text-blue-600">
              Shop
            </span>

            <span className="text-gray-900">
              Sense
            </span>

          </div>

          {/* Desktop Search Bar */}

          <div className="hidden md:flex flex-1 max-w-2xl">

            <div className="relative w-full">

              <Search
                className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400"
                size={20}
              />

              <input
                type="search"
                aria-label="Search products"
                placeholder="Search for products, brands and more..."
                className="w-full bg-gray-100 rounded-full py-3 pl-12 pr-4 outline-none focus:ring-2 focus:ring-blue-500"
              />

            </div>

          </div>

          {/* Navigation Icons */}

          <div className="flex items-center gap-4 sm:gap-6">

            {/* Wishlist */}

            <button
              type="button"
              aria-label={`Wishlist, ${wishlistCount} products`}
              className="relative text-gray-600 hover:text-red-500 transition cursor-pointer"
            >

              <Heart size={24} />

              {wishlistCount > 0 && (

                <span className="absolute -top-2 -right-2 bg-red-500 text-white text-xs rounded-full min-w-5 h-5 px-1 flex items-center justify-center">

                  {wishlistCount}

                </span>

              )}

            </button>

            {/* Shopping Cart */}

            <button
              type="button"
              aria-label={`Shopping cart, ${cartCount} items`}
              className="relative text-gray-600 hover:text-blue-600 transition cursor-pointer"
            >

              <ShoppingCart size={24} />

              {cartCount > 0 && (

                <span className="absolute -top-2 -right-2 bg-blue-600 text-white text-xs rounded-full min-w-5 h-5 px-1 flex items-center justify-center">

                  {cartCount}

                </span>

              )}

            </button>

            {/* Login */}

            <button
              type="button"
              aria-label="Login"
              className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2.5 rounded-full hover:bg-blue-700 transition cursor-pointer"
            >

              <User size={18} />

              <span className="hidden sm:block">
                Login
              </span>

            </button>

          </div>

        </div>

        {/* Mobile Search Bar */}

        <div className="relative mt-4 md:hidden">

          <Search
            className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400"
            size={20}
          />

          <input
            type="search"
            aria-label="Search products"
            placeholder="Search products..."
            className="w-full bg-gray-100 rounded-full py-3 pl-12 pr-4 outline-none focus:ring-2 focus:ring-blue-500"
          />

        </div>

      </div>

    </header>
  );
}

export default Navbar;