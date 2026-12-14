import { Search, ShoppingCart, Heart, User } from "lucide-react";

function Navbar() {
  return (
    <header className="bg-white border-b border-gray-200 sticky top-0 z-50">

      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between gap-6">

        {/* Logo */}
        <div className="text-3xl font-bold tracking-tight">
          <span className="text-blue-600">Shop</span>
          <span className="text-gray-900">Sense</span>
        </div>

        {/* Search Bar */}
        <div className="hidden md:flex flex-1 max-w-2xl">

          <div className="relative w-full">

            <Search
              className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400"
              size={20}
            />

            <input
              type="text"
              placeholder="Search for products, brands and more..."
              className="w-full bg-gray-100 rounded-full py-3 pl-12 pr-4 outline-none focus:ring-2 focus:ring-blue-500"
            />

          </div>

        </div>

        {/* Navigation Icons */}
        <div className="flex items-center gap-5">

          <button
            aria-label="Wishlist"
            className="text-gray-600 hover:text-red-500 transition cursor-pointer"
          >
            <Heart size={24} />
          </button>

          <button
            aria-label="Shopping cart"
            className="relative text-gray-600 hover:text-blue-600 transition cursor-pointer"
          >
            <ShoppingCart size={24} />

            <span className="absolute -top-2 -right-2 bg-blue-600 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
              0
            </span>

          </button>

          <button className="flex items-center gap-2 bg-blue-600 text-white px-5 py-2.5 rounded-full hover:bg-blue-700 transition cursor-pointer">

            <User size={18} />

            <span className="hidden sm:block">
              Login
            </span>

          </button>

        </div>

      </div>

    </header>
  );
}

export default Navbar;