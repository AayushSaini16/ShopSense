import { Heart, ShoppingCart, Star } from "lucide-react";
import formatPrice from "../utils/formatPrice";

function ProductCard({ product }) {

  const {
    name,
    brand,
    price,
    originalPrice,
    rating,
    reviews,
    image,
  } = product;

  const discount =
    originalPrice > price
      ? Math.round(
          ((originalPrice - price) / originalPrice) * 100
        )
      : 0;

  return (
    <article className="group bg-white rounded-2xl border border-gray-200 overflow-hidden hover:shadow-xl transition-all duration-300">

      {/* Product Image */}

      <div className="relative h-60 overflow-hidden bg-gray-100">

        <img
          src={image}
          alt={name}
          loading="lazy"
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
        />

        {/* Discount Badge */}

        {discount > 0 && (
          <span className="absolute top-3 left-3 bg-green-600 text-white text-xs font-semibold px-3 py-1 rounded-full">
            {discount}% OFF
          </span>
        )}

        {/* Wishlist Button */}

        <button
          type="button"
          aria-label={`Add ${name} to wishlist`}
          disabled
          className="absolute top-3 right-3 bg-white p-2 rounded-full shadow-md"
        >
          <Heart size={20} className="text-gray-600" />
        </button>

      </div>

      {/* Product Information */}

      <div className="p-5">

        <p className="text-sm text-gray-500 font-medium mb-1">
          {brand}
        </p>

        <h3 className="font-semibold text-gray-900 text-lg line-clamp-2 min-h-14">
          {name}
        </h3>

        {/* Product Rating */}

        <div className="flex items-center gap-2 mt-3">

          <div className="flex items-center gap-1 bg-green-600 text-white text-xs font-semibold px-2 py-1 rounded-md">

            <span>{rating}</span>

            <Star size={13} fill="currentColor" />

          </div>

          <span className="text-sm text-gray-500">
            ({reviews.toLocaleString("en-IN")} reviews)
          </span>

        </div>

        {/* Product Price */}

        <div className="flex items-center flex-wrap gap-3 mt-4">

          <span className="text-xl font-bold text-gray-900">
            {formatPrice(price)}
          </span>

          {discount > 0 && (
            <span className="text-sm text-gray-400 line-through">
              {formatPrice(originalPrice)}
            </span>
          )}

        </div>

        {/* Add to Cart Button */}

        <button
          type="button"
          disabled
          className="w-full mt-5 bg-blue-600 text-white py-3 rounded-xl flex items-center justify-center gap-2 font-medium"
        >

          <ShoppingCart size={18} />

          Add to Cart

        </button>

      </div>

    </article>
  );
}

export default ProductCard;