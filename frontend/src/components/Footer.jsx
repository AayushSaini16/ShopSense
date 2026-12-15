import { Link } from "react-router-dom";

import {
  ArrowUp,
  ShoppingBag,
  Heart,
  ShoppingCart,
  ExternalLink,
} from "lucide-react";


function Footer() {

  const currentYear = new Date().getFullYear();

  const categories = [
    "Electronics",
    "Fashion",
    "Mobiles",
    "Audio",
    "Watches",
    "Furniture",
    "Sports",
  ];


  function scrollToTop() {

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });

  }


  return (

    <footer className="bg-gray-950 text-gray-300 mt-16">

      {/* Main Footer */}

      <div className="max-w-7xl mx-auto px-6 py-14">

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-10">


          {/* Brand */}

          <div>

            <Link
              to="/"
              className="inline-flex items-center gap-3"
            >

              <ShoppingBag
                size={30}
                className="text-blue-500"
              />

              <span className="text-3xl font-bold tracking-tight">

                <span className="text-blue-500">
                  Shop
                </span>

                <span className="text-white">
                  Sense
                </span>

              </span>

            </Link>

            <p className="text-gray-400 leading-7 mt-5 text-sm">

              Discover products across your favourite categories,
              save items you love and explore related products.

            </p>

          </div>


          {/* Quick Links */}

          <div>

            <h3 className="text-white font-semibold text-lg mb-5">

              Quick Links

            </h3>

            <div className="flex flex-col gap-4">

              <Link
                to="/"
                className="hover:text-blue-400 transition w-fit"
              >
                Home
              </Link>

              <Link
                to="/cart"
                className="flex items-center gap-2 hover:text-blue-400 transition w-fit"
              >

                <ShoppingCart size={17} />

                Shopping Cart

              </Link>

              <Link
                to="/wishlist"
                className="flex items-center gap-2 hover:text-blue-400 transition w-fit"
              >

                <Heart size={17} />

                Wishlist

              </Link>

            </div>

          </div>


          {/* Categories */}

          <div>

            <h3 className="text-white font-semibold text-lg mb-5">

              Categories

            </h3>

            <div className="flex flex-col gap-3">

              {categories.map((category) => (

                <Link
                  key={category}
                  to={`/?category=${encodeURIComponent(category)}`}
                  className="hover:text-blue-400 transition w-fit"
                >

                  {category}

                </Link>

              ))}

            </div>

          </div>


          {/* About Project */}

          <div>

            <h3 className="text-white font-semibold text-lg mb-5">

              About ShopSense

            </h3>

            <p className="text-gray-400 text-sm leading-7">

              A shopping platform exploring product discovery,
              recommendation algorithms and modern web development.

            </p>

            <a
              href="https://github.com/AayushSaini16/ShopSense"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 bg-gray-800 hover:bg-gray-700 text-white px-5 py-3 rounded-xl mt-5 transition"
            >

              <ExternalLink size={20} />

              View on GitHub

            </a>

          </div>

        </div>

      </div>


      {/* Bottom Footer */}

      <div className="border-t border-gray-800">

        <div className="max-w-7xl mx-auto px-6 py-6 flex flex-col sm:flex-row items-center justify-between gap-4">

          <p className="text-gray-400 text-sm">

            © {currentYear} ShopSense. Built by Aayush Saini.

          </p>

          <button
            type="button"
            onClick={scrollToTop}
            className="flex items-center gap-2 text-gray-400 hover:text-white transition cursor-pointer"
          >

            Back to top

            <ArrowUp size={18} />

          </button>

        </div>

      </div>

    </footer>

  );

}

export default Footer;