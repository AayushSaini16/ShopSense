import { Heart, ShoppingCart, Star } from "lucide-react";

import formatPrice from "../utils/formatPrice";
import useShop from "../hooks/useShop";
import calculateDiscount from "../utils/calculateDiscount";
import { Link } from "react-router-dom";
import ProductImage from "./ProductImage.jsx";

function ProductCard({ product }) {

  const {
    addToCart,
    toggleWishlist,
    isWishlisted,
    cart,
  } = useShop();

  const {
    id,
    name,
    brand,
    price,
    originalPrice,
    rating,
    reviews,
    image,
  } = product;

  const discount = calculateDiscount(
  originalPrice,
  price
  );

  const wishlisted = isWishlisted(id);

  const cartItem = cart.find(
    (item) => item.id === id
  );

  return (
    <article className="group bg-white rounded-2xl border border-gray-200 overflow-hidden hover:shadow-xl transition-all duration-300">

      {/* Product Image */}

      <div className="relative h-60 overflow-hidden bg-gray-100">

        <Link
  to={`/products/${id}`}
  className="block w-full h-full"
>

  <ProductImage
    src={image}
    alt={name}
    className="w-full h-full"
    imageClassName="group-hover:scale-105"
  />

</Link>

        {/* Discount Badge */}

        {discount > 0 && (
          <span className="absolute top-3 left-3 bg-green-600 text-white text-xs font-semibold px-3 py-1 rounded-full">
            {discount}% OFF
          </span>
        )}

        {/* Wishlist Button */}

        <button
          type="button"
          onClick={() => toggleWishlist(product)}
          aria-label={
            wishlisted
              ? `Remove ${name} from wishlist`
              : `Add ${name} to wishlist`
          }
          aria-pressed={wishlisted}
          className="absolute top-3 right-3 bg-white p-2 rounded-full shadow-md cursor-pointer hover:scale-110 transition"
        >

          <Heart
            size={20}
            className={
              wishlisted
                ? "text-red-500 fill-red-500"
                : "text-gray-600 hover:text-red-500"
            }
          />

        </button>

      </div>

      {/* Product Information */}

      <div className="p-5">

        <p className="text-sm text-gray-500 font-medium mb-1">
          {brand}
        </p>

        <Link to={`/products/${id}`}>

  <h3 className="font-semibold text-gray-900 text-lg line-clamp-2 min-h-14 hover:text-blue-600 transition">

    {name}

  </h3>

</Link>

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
          onClick={() => addToCart(product)}
          className="w-full mt-5 bg-blue-600 hover:bg-blue-700 active:scale-95 text-white py-3 rounded-xl flex items-center justify-center gap-2 font-medium cursor-pointer transition-all"
        >

          <ShoppingCart size={18} />

          {cartItem
            ? `Add More (${cartItem.quantity} in cart)`
            : "Add to Cart"}

        </button>

      </div>

    </article>
  );
}

export default ProductCard;