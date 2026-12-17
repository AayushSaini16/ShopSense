import { Link } from "react-router-dom";

import {
  ShoppingCart,
  Heart,
  User,
} from "lucide-react";

import useShop from "../hooks/useShop";

import SearchBar from "./SearchBar.jsx";

import useAuth from "../hooks/useAuth.js";

import toast from "react-hot-toast";

function Navbar() {

  const { cartCount, wishlistCount } = useShop();

  const {
    user,
    isAuthenticated,
    logout,
  } = useAuth();


  async function handleLogout() {

    try {

      await logout();

      toast.success(
        "Logged out successfully"
      );

    } catch {

      toast.error(
        "Signed out locally. Server logout could not be confirmed."
      );

    }

  }

  return (

    <header className="bg-white border-b border-gray-200 sticky top-0 z-50">

      <div className="max-w-7xl mx-auto px-6 py-4">

        <div className="flex flex-wrap items-center justify-between gap-4 md:gap-6">

          {/* Logo */}

          <Link
            to="/"
            className="text-3xl font-bold tracking-tight order-1"
          >

            <span className="text-blue-600">
              Shop
            </span>

            <span className="text-gray-900">
              Sense
            </span>

          </Link>

          {/* Search Bar */}

          <div className="w-full md:flex-1 md:max-w-2xl order-3 md:order-2">

            <SearchBar />

          </div>

          {/* Navigation Icons */}

          <div className="flex items-center gap-4 sm:gap-6 order-2 md:order-3">

            {/* Wishlist */}

            <Link
              to="/wishlist"
              aria-label={`Wishlist, ${wishlistCount} products`}
              className="relative text-gray-600 hover:text-red-500 transition"
            >

              <Heart size={24} />

              {wishlistCount > 0 && (

                <span className="absolute -top-2 -right-2 bg-red-500 text-white text-xs rounded-full min-w-5 h-5 px-1 flex items-center justify-center">

                  {wishlistCount}

                </span>

              )}

            </Link>

            {/* Shopping Cart */}

            <Link
              to="/cart"
              aria-label={`Shopping cart, ${cartCount} items`}
              className="relative text-gray-600 hover:text-blue-600 transition"
            >

              <ShoppingCart size={24} />

              {cartCount > 0 && (

                <span className="absolute -top-2 -right-2 bg-blue-600 text-white text-xs rounded-full min-w-5 h-5 px-1 flex items-center justify-center">

                  {cartCount}

                </span>

              )}

            </Link>

            {/* Login */}

            {/* Customer Authentication */}

{isAuthenticated ? (

  <div className="flex items-center gap-3">

    <div className="flex items-center gap-2">

      <div className="flex items-center justify-center
      h-9 w-9 bg-blue-100 text-blue-700
      font-bold rounded-full">

        {user.name.charAt(0).toUpperCase()}

      </div>

      <span className="hidden lg:block
      text-sm font-semibold text-gray-800">

        {user.name.split(" ")[0]}

      </span>

    </div>


    <button
      type="button"
      onClick={handleLogout}
      className="text-sm font-medium text-red-600
      hover:text-red-700 cursor-pointer"
    >

      Logout

    </button>

  </div>

) : (

  <button
    type="button"
    aria-label="Login"
    disabled
    title="Login page coming in the next step"
    className="flex items-center gap-2
    bg-blue-600 text-white px-4 py-2.5
    rounded-full opacity-80"
  >

    <User size={18} />

    <span className="hidden sm:block">

      Login

    </span>

  </button>

)}

          </div>

        </div>

      </div>

    </header>

  );
}

export default Navbar;