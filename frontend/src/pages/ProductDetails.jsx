import { useEffect, useRef, useState } from "react";

import useAuth from "../hooks/useAuth.js";

import {
  recordInteraction,
} from "../services/interactionService.js";

import {
  Link,
  useNavigate,
  useParams,
} from "react-router-dom";

import {
  ArrowLeft,
  Heart,
  Star,
  Minus,
  Plus,
  ShoppingCart,
  Truck,
} from "lucide-react";

import useShop from "../hooks/useShop.js";

import useProduct from "../hooks/useProduct.js";

import useDocumentTitle from "../hooks/useDocumentTitle.js";

import formatPrice from "../utils/formatPrice.js";

import calculateDiscount from "../utils/calculateDiscount.js";

import {
  addRecentlyViewed,
} from "../utils/recentlyViewed.js";

import ProductImage from "../components/ProductImage.jsx";

import RelatedProducts from "../components/RelatedProducts.jsx";

import RecentlyViewed from "../components/RecentlyViewed.jsx";

import ProductError from "../components/ProductError.jsx";

import ProductNotFound from "../components/ProductNotFound.jsx";

import ProductDetailsSkeleton from "../components/ProductDetailsSkeleton.jsx";


// Product page

function ProductDetails() {

  const { id } = useParams();

  const {
    product,
    loading,
    error,
    notFound,
    retry,
  } = useProduct(id);


  useDocumentTitle(
    product
      ? product.name
      : notFound
      ? "Product Not Found"
      : "Product Details"
  );


  // Loading state

  if (loading) {

    return <ProductDetailsSkeleton />;

  }


  // Product unavailable

  if (notFound) {

    return <ProductNotFound />;

  }


  // Network or server error

  if (error) {

    return (

      <main className="max-w-7xl mx-auto px-6 py-12">

        <ProductError
          message={error}
          onRetry={retry}
        />

      </main>

    );

  }


  if (!product) {

    return <ProductNotFound />;

  }


  return (

    <ProductDetailsContent
      key={product.id}
      product={product}
    />

  );

}


// Product details content

function ProductDetailsContent({ product }) {

  const navigate = useNavigate();

  const { user, isAuthenticated } = useAuth();

  const lastTrackedView = useRef(null);

  const [quantity, setQuantity] = useState(1);

  const {
    cart,
    addToCart,
    toggleWishlist,
    isWishlisted,
  } = useShop();


  const {
    id,
    name,
    brand,
    category,
    price,
    originalPrice,
    rating,
    reviews,
    description,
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

  const subtotal = price * quantity;

  // Record product viewing history

// Maintain local browsing history

useEffect(() => {

  addRecentlyViewed(id);

}, [id]);


// Record authenticated product views

useEffect(() => {

  if (!isAuthenticated || !user?.id || !id) {
    return;
  }

  const viewKey = `${user.id}-${id}`;

  if (lastTrackedView.current === viewKey) {
    return;
  }

  lastTrackedView.current = viewKey;

  void recordInteraction(id, "view");

}, [id, user?.id, isAuthenticated]);


  // Increase selected quantity

  function increaseSelectedQuantity() {

    setQuantity((prev) => Math.min(prev + 1, 10));

  }


  // Decrease selected quantity

  function decreaseSelectedQuantity() {

    setQuantity((prev) => Math.max(prev - 1, 1));

  }


  // Add selected quantity to cart

  function handleAddToCart() {

    addToCart(product, quantity);

    setQuantity(1);

  }


  // Add to cart and navigate

  function handleBuyNow() {

    addToCart(product, quantity);

    navigate("/cart");

  }


  return (

    <main className="max-w-7xl mx-auto px-6 py-8">

      {/* Back navigation */}

      <Link
        to="/"
        className="inline-flex items-center gap-2 text-blue-600 hover:underline mb-8"
      >

        <ArrowLeft size={18} />

        Browse Products

      </Link>


      {/* Product Details Container */}

      <div className="bg-white border border-gray-200 rounded-3xl p-6 md:p-10">

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-10">

          {/* Left Side - Product Image */}

          <div className="relative">

            <ProductImage
  src={image}
  alt={name}
  loading="eager"
  className="w-full h-80 md:h-[480px] rounded-2xl"
  imageClassName="hover:scale-105"
/>


            {/* Discount Badge */}

            {discount > 0 && (

              <span className="absolute top-5 left-5 bg-green-600 text-white text-sm font-semibold px-4 py-2 rounded-full">

                {discount}% OFF

              </span>

            )}


            {/* Wishlist */}

            <button
              type="button"
              onClick={() => toggleWishlist(product)}
              aria-label={
                wishlisted
                  ? "Remove from wishlist"
                  : "Add to wishlist"
              }
              aria-pressed={wishlisted}
              className="absolute top-5 right-5 bg-white rounded-full p-3 shadow-lg hover:scale-110 transition cursor-pointer"
            >

              <Heart
                size={26}
                className={
                  wishlisted
                    ? "text-red-500 fill-red-500"
                    : "text-gray-600"
                }
              />

            </button>

          </div>


          {/* Right Side - Product Information */}

          <div>

            <span className="inline-block bg-blue-50 text-blue-600 text-sm font-medium px-4 py-1.5 rounded-full">

              {category}

            </span>

            <p className="text-gray-500 font-medium mt-5">

              {brand}

            </p>

            <h1 className="text-3xl md:text-4xl font-bold text-gray-900 mt-2 leading-tight">

              {name}

            </h1>


            {/* Rating */}

            <div className="flex items-center gap-3 mt-5">

              <div className="flex items-center gap-1 bg-green-600 text-white px-3 py-1 rounded-lg font-semibold">

                {rating}

                <Star
                  size={16}
                  fill="currentColor"
                />

              </div>

              <span className="text-gray-500">

                {reviews.toLocaleString("en-IN")} reviews

              </span>

            </div>


            {/* Price */}

            <div className="flex flex-wrap items-center gap-4 mt-7">

              <span className="text-4xl font-bold text-gray-900">

                {formatPrice(price)}

              </span>

              {discount > 0 && (

                <span className="text-xl text-gray-400 line-through">

                  {formatPrice(originalPrice)}

                </span>

              )}

            </div>

            {discount > 0 && (

              <p className="text-green-600 font-medium mt-3">

                You save {formatPrice(originalPrice - price)}
                {" "}per item

              </p>

            )}


            {/* Description */}

            <div className="mt-7">

              <h2 className="font-semibold text-gray-900 text-lg">

                Product Description

              </h2>

              <p className="text-gray-600 leading-7 mt-2">

                {description}

              </p>

            </div>


            {/* Quantity Selector */}

            <div className="mt-8">

              <h2 className="font-semibold text-gray-900 mb-3">

                Quantity

              </h2>

              <div className="flex items-center gap-5">

                <button
                  type="button"
                  onClick={decreaseSelectedQuantity}
                  disabled={quantity <= 1}
                  aria-label="Decrease quantity"
                  className="w-11 h-11 rounded-xl border border-gray-300 flex items-center justify-center hover:bg-gray-100 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                >

                  <Minus size={18} />

                </button>

                <span className="text-xl font-semibold">

                  {quantity}

                </span>

                <button
                  type="button"
                  onClick={increaseSelectedQuantity}
                  disabled={quantity >= 10}
                  aria-label="Increase quantity"
                  className="w-11 h-11 rounded-xl border border-gray-300 flex items-center justify-center hover:bg-gray-100 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                >

                  <Plus size={18} />

                </button>

              </div>

            </div>


            {/* Subtotal */}

            <div className="flex justify-between items-center bg-gray-50 rounded-xl p-4 mt-6">

              <span className="font-medium text-gray-600">

                Subtotal

              </span>

              <span className="font-bold text-xl">

                {formatPrice(subtotal)}

              </span>

            </div>


            {/* Action Buttons */}

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mt-6">

              <button
                type="button"
                onClick={handleAddToCart}
                className="flex items-center justify-center gap-2 bg-blue-600 text-white py-4 rounded-xl font-semibold hover:bg-blue-700 transition cursor-pointer"
              >

                <ShoppingCart size={20} />

                Add to Cart

              </button>

              <button
                type="button"
                onClick={handleBuyNow}
                className="bg-gray-900 text-white py-4 rounded-xl font-semibold hover:bg-gray-800 transition cursor-pointer"
              >

                Buy Now

              </button>

            </div>


            {/* Existing Cart Information */}

            {cartItem && (

              <p
                aria-live="polite"
                className="text-green-600 text-sm font-medium mt-4"
              >

                {cartItem.quantity} of this product in your cart.

              </p>

            )}


            {/* Delivery Information */}

            <div className="flex items-center gap-3 mt-7 text-gray-600 text-sm">

              <Truck
                size={21}
                className="text-blue-600"
              />

              Free delivery on orders of ₹999 or more

            </div>

          </div>

        </div>

      </div>

       {/* Related Products */}

      <RelatedProducts
        currentProduct={product}
      />


      {/* Recently Viewed Products */}

      <RecentlyViewed
        key={id}
        currentProductId={id}
      />

    </main>

  );

}

export default ProductDetails;