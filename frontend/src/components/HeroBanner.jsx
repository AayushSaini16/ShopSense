import { ArrowRight } from "lucide-react";
import ProductImage from "./ProductImage.jsx";

function HeroBanner() {
  return (
    <section className="max-w-7xl mx-auto px-6 py-6">

      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-blue-700 to-indigo-600">

        <div className="flex flex-col md:flex-row items-center justify-between px-8 md:px-16 py-12">

          {/* Left Section */}
          <div className="text-white max-w-lg">

            <span className="inline-block bg-white/20 text-sm font-medium px-4 py-2 rounded-full mb-5">
              Explore New Arrivals
            </span>

            <h1 className="text-4xl md:text-6xl font-bold leading-tight mb-5">
              Discover Your
              <br />
              Next Favourite.
            </h1>

            <p className="text-blue-100 text-lg mb-8">
              Explore trending products and discover personalized
              recommendations based on your interests.
            </p>

            <a
              href="#products"
              className="inline-flex items-center gap-3 bg-white text-blue-700 font-semibold px-7 py-3 rounded-full hover:bg-gray-100 transition"
            >
              Shop Now
              <ArrowRight size={20} />
            </a>

          </div>

          {/* Right Section */}
          <div className="mt-8 md:mt-0 w-full max-w-80">

            <ProductImage
  src="https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=800&auto=format&fit=crop"
  alt="Red sports shoes"
  loading="eager"
  className="w-full max-w-80 h-72 rounded-2xl shadow-2xl"
/>

          </div>

        </div>

      </div>

    </section>
  );
}

export default HeroBanner;