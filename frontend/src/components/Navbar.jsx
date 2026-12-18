import { Link } from "react-router-dom";

import {
  ShoppingCart,
  Heart,
  User,
} from "lucide-react";

import { Brain } from "lucide-react";

import useShop from "../hooks/useShop";

import SearchBar from "./SearchBar.jsx";

import useAuth from "../hooks/useAuth.js";

import ProfileDropdown from "./ProfileDropdown.jsx";

function Navbar() {

  const { cartCount, wishlistCount } = useShop();

  const { isAuthenticated } = useAuth();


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

<Link
  to="/recommendation-lab"
  aria-label="Open ML Recommendation Lab"
  title="ML Recommendation Lab"
  className="flex shrink-0 items-center gap-2 rounded-xl border border-blue-200 bg-blue-50 px-3 py-2 font-semibold text-blue-700 transition hover:border-blue-400 hover:bg-blue-100"
>

  <Brain size={21} />

  <span className="hidden text-sm lg:inline">

    ML Lab

  </span>

</Link>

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

  <ProfileDropdown />

) : (

  <Link
    to="/login"
    aria-label="Login"
    className="flex items-center gap-2
    bg-blue-600 text-white px-4 py-2.5
    rounded-full hover:bg-blue-700 transition"
  >

    <User size={18} />

    <span className="hidden sm:block">

      Login

    </span>

  </Link>

)}

          </div>

        </div>

      </div>

    </header>

  );
}

export default Navbar;