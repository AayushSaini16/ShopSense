import { Link } from "react-router-dom";

import {
  ShoppingCart,
  Plus,
  Minus,
  Trash2,
  ArrowLeft,
  Truck,
} from "lucide-react";

import useShop from "../hooks/useShop";
import formatPrice from "../utils/formatPrice";
import ProductImage from "../components/ProductImage.jsx";
import useDocumentTitle from "../hooks/useDocumentTitle.js";  

function Cart() {

  useDocumentTitle("Shopping Cart");

  const {
    cart,
    cartCount,
    cartTotal,
    increaseQuantity,
    decreaseQuantity,
    removeFromCart,
    clearCart,
  } = useShop();

  // Calculate total original price

  const originalTotal = cart.reduce(
    (total, item) =>
      total + item.originalPrice * item.quantity,
    0
  );

  // Calculate savings

  const totalSavings = originalTotal - cartTotal;

  // Delivery charges

  const deliveryCharge =
    cartTotal >= 999 || cartTotal === 0 ? 0 : 99;

  // Final payable amount

  const finalTotal = cartTotal + deliveryCharge;

  function handleClearCart() {

  const confirmed = window.confirm(
    "Are you sure you want to remove all products from your cart?"
  );

  if (confirmed) {
    clearCart();
  }

}

  // Empty cart

  if (cart.length === 0) {

    return (
      <main className="max-w-7xl mx-auto px-6 py-24">

        <div className="flex flex-col items-center text-center">

          <div className="bg-blue-100 p-8 rounded-full mb-6">

            <ShoppingCart
              size={64}
              className="text-blue-600"
            />

          </div>

          <h1 className="text-3xl font-bold text-gray-900">
            Your cart is empty
          </h1>

          <p className="text-gray-500 mt-3 mb-8">
            Discover products and add them to your cart.
          </p>

          <Link
            to="/"
            className="bg-blue-600 text-white px-8 py-3 rounded-xl hover:bg-blue-700 transition"
          >
            Start Shopping
          </Link>

        </div>

      </main>
    );

  }

  return (
    <main className="max-w-7xl mx-auto px-6 py-10">

      {/* Page Heading */}

      <div className="flex items-center justify-between gap-4 mb-8">

        <h1 className="text-3xl font-bold text-gray-900">
          Shopping Cart ({cartCount})
        </h1>

        <button
  type="button"
  onClick={handleClearCart}
  className="text-red-500 hover:text-red-700 font-medium cursor-pointer"
>
  Clear Cart
</button>

      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">

        {/* Cart Products */}

        <div className="lg:col-span-2 space-y-5">

          {cart.map((item) => (

            <article
              key={item.id}
              className="bg-white border border-gray-200 rounded-2xl p-5 flex flex-col sm:flex-row gap-6"
            >

              {/* Product Image */}

              <ProductImage
  src={item.image}
  alt={item.name}
  className="w-full sm:w-36 h-36 rounded-xl shrink-0"
/>

              {/* Product Details */}

              <div className="flex-1">

                <p className="text-sm text-gray-500">
                  {item.brand}
                </p>

                <h2 className="text-lg font-semibold text-gray-900 mt-1">
                  {item.name}
                </h2>

                <div className="flex items-center gap-3 mt-3">

                  <span className="text-xl font-bold">
                    {formatPrice(item.price)}
                  </span>

                  <span className="text-gray-400 line-through">
                    {formatPrice(item.originalPrice)}
                  </span>

                </div>

                {/* Quantity Controls */}

                <div className="flex items-center gap-4 mt-5">

                  <button
                    onClick={() => decreaseQuantity(item.id)}
                    aria-label={`Decrease quantity of ${item.name}`}
                    className="w-9 h-9 border border-gray-300 rounded-lg flex items-center justify-center hover:bg-gray-100 cursor-pointer"
                  >
                    <Minus size={16} />
                  </button>

                  <span className="font-semibold text-lg">
                    {item.quantity}
                  </span>

                  <button
                    onClick={() => increaseQuantity(item.id)}
                    aria-label={`Increase quantity of ${item.name}`}
                    className="w-9 h-9 border border-gray-300 rounded-lg flex items-center justify-center hover:bg-gray-100 cursor-pointer"
                  >
                    <Plus size={16} />
                  </button>

                </div>

              </div>

              {/* Subtotal and Remove */}

              <div className="flex sm:flex-col justify-between items-end gap-4">

                <span className="text-xl font-bold text-gray-900">
                  {formatPrice(item.price * item.quantity)}
                </span>

                <button
                  onClick={() => removeFromCart(item.id)}
                  className="flex items-center gap-2 text-red-500 hover:text-red-700 cursor-pointer"
                >
                  <Trash2 size={18} />
                  Remove
                </button>

              </div>

            </article>

          ))}

          {/* Continue Shopping */}

          <Link
            to="/"
            className="inline-flex items-center gap-2 text-blue-600 font-medium hover:underline mt-4"
          >
            <ArrowLeft size={18} />
            Continue Shopping
          </Link>

        </div>

        {/* Order Summary */}

        <aside className="lg:col-span-1">

          <div className="bg-white border border-gray-200 rounded-2xl p-6 lg:sticky lg:top-28">

            <h2 className="text-xl font-bold mb-6">
              Order Summary
            </h2>

            <div className="space-y-4">

              <div className="flex justify-between">

                <span className="text-gray-600">
                  Price ({cartCount} items)
                </span>

                <span className="font-medium">
                  {formatPrice(originalTotal)}
                </span>

              </div>

              <div className="flex justify-between">

                <span className="text-gray-600">
                  Discount
                </span>

                <span className="text-green-600 font-medium">
                  -{formatPrice(totalSavings)}
                </span>

              </div>

              <div className="flex justify-between">

                <span className="text-gray-600">
                  Delivery Charges
                </span>

                <span
                  className={
                    deliveryCharge === 0
                      ? "text-green-600 font-medium"
                      : "font-medium"
                  }
                >

                  {deliveryCharge === 0
                    ? "FREE"
                    : formatPrice(deliveryCharge)}

                </span>

              </div>

            </div>

            <div className="border-t border-gray-200 my-6" />

            {/* Final Amount */}

            <div className="flex justify-between text-xl font-bold">

              <span>Total Amount</span>

              <span>{formatPrice(finalTotal)}</span>

            </div>

            {/* Savings */}

            <div className="bg-green-50 text-green-700 rounded-xl p-4 mt-5 text-sm font-medium">

              You save {formatPrice(totalSavings)} on products

            </div>

            {/* Delivery Information */}

            <div className="flex items-center gap-2 text-sm text-gray-500 mt-5">

              <Truck size={18} />

              Free delivery on orders of ₹999 or more

            </div>

            {/* Checkout Button */}

            <button
              disabled
              className="w-full bg-blue-600 text-white py-4 rounded-xl font-semibold mt-6 opacity-60 cursor-not-allowed"
            >
              Proceed to Checkout
            </button>

          </div>

        </aside>

      </div>

    </main>
  );
}

export default Cart;