import { useState, useEffect } from "react";
import ShopContext from "./ShopContext";
import toast from "react-hot-toast";

import {
  recordInteraction,
} from "../services/interactionService.js";

function loadStoredItems(key) {
  try {
    const storedItems = localStorage.getItem(key);
    if (!storedItems) {
      return [];
    }

    const parsedItems = JSON.parse(storedItems);
    return Array.isArray(parsedItems) ? parsedItems : [];
  } catch {
    return [];
  }
}

function ShopProvider({ children, userId = null }) {
  const cartKey = userId
    ? `shopsense_cart_${userId}`
    : "shopsense_cart";

  const wishlistKey = userId
    ? `shopsense_wishlist_${userId}`
    : "shopsense_wishlist";

  const [cart, setCart] = useState(() => {
    return loadStoredItems(cartKey);
  });

  const [wishlist, setWishlist] = useState(() => {
    return loadStoredItems(wishlistKey);
  });

  // Reload both lists before effects can save the previous user's items.
  const [loadedCartKey, setLoadedCartKey] = useState(cartKey);
  if (loadedCartKey !== cartKey) {
    setLoadedCartKey(cartKey);
    setCart(loadStoredItems(cartKey));
    setWishlist(loadStoredItems(wishlistKey));
  }

  useEffect(() => {
    try {
      localStorage.setItem(cartKey, JSON.stringify(cart));
    } catch (error) {
      console.error("Unable to save cart:", error);
    }
  }, [cart, cartKey]);

  useEffect(() => {
    try {
      localStorage.setItem(wishlistKey, JSON.stringify(wishlist));
    } catch (error) {
      console.error("Unable to save wishlist:", error);
    }
  }, [wishlist, wishlistKey]);

  // Add product to cart
  function addToCart(product, quantity = 1) {

  if (!Number.isSafeInteger(quantity) || quantity < 1) {

    toast.error("Invalid product quantity");

    return;

  }

  setCart((prevCart) => {

    const existingProduct = prevCart.find(
      (item) => item.id === product.id
    );

    if (existingProduct) {

      return prevCart.map((item) =>

        item.id === product.id

          ? {
              ...item,
              quantity: item.quantity + quantity,
            }

          : item

      );

    }

    return [
      ...prevCart,
      {
        ...product,
        quantity,
      },
    ];

  });

  // Record authenticated customer interaction

  if (userId) {

    void recordInteraction(
      product.id,
      "cart"
    );

  }

  toast.success(
    `${quantity} × ${product.name} added to cart`,
    {
      id: `cart-add-${product.id}`,
    }
  );

}

  // Remove product from cart
  function removeFromCart(productId) {
    const product = cart.find((item) => item.id === productId);
    if (!product) {
      return;
    }

    setCart((prevCart) =>
      prevCart.filter((item) => item.id !== productId)
    );

    toast.success(`${product.name} removed from cart`, {
      id: `cart-remove-${productId}`,
    });
  }

  // Increase quantity
  function increaseQuantity(productId) {
    setCart((prevCart) =>
      prevCart.map((item) =>
        item.id === productId
          ? { ...item, quantity: item.quantity + 1 }
          : item
      )
    );
  }

  // Decrease quantity
  function decreaseQuantity(productId) {
    const product = cart.find((item) => item.id === productId);
    if (!product) {
      return;
    }

    if (product.quantity === 1) {
      removeFromCart(productId);
      return;
    }

    setCart((prevCart) =>
      prevCart.map((item) =>
        item.id === productId
          ? { ...item, quantity: item.quantity - 1 }
          : item
      )
    );
  }

  // Clear entire cart
  function clearCart() {
    if (cart.length === 0) {
      return;
    }

    setCart([]);
    toast.success("Cart cleared successfully", {
      id: "clear-cart",
    });
  }

  // Toggle wishlist
  function toggleWishlist(product) {

  const alreadyExists = wishlist.some(
    (item) => item.id === product.id
  );

  setWishlist((prevWishlist) => {

    const isPresent = prevWishlist.some(
      (item) => item.id === product.id
    );

    if (isPresent) {

      return prevWishlist.filter(
        (item) => item.id !== product.id
      );

    }

    return [...prevWishlist, product];

  });

  if (alreadyExists) {

    toast(
      `${product.name} removed from wishlist`,
      {
        icon: "💔",
        id: `wishlist-${product.id}`,
      }
    );

  } else {

    // Record wishlist additions only

    if (userId) {

      void recordInteraction(
        product.id,
        "wishlist"
      );

    }

    toast(
      `${product.name} added to wishlist`,
      {
        icon: "❤️",
        id: `wishlist-${product.id}`,
      }
    );

  }

}

  function isWishlisted(productId) {
    return wishlist.some((item) => item.id === productId);
  }

  const cartCount = cart.reduce(
    (total, item) => total + item.quantity,
    0
  );

  const cartTotal = cart.reduce(
    (total, item) => total + item.price * item.quantity,
    0
  );

  const wishlistCount = wishlist.length;

  const value = {
    cart,
    wishlist,
    addToCart,
    removeFromCart,
    increaseQuantity,
    decreaseQuantity,
    clearCart,
    toggleWishlist,
    isWishlisted,
    cartCount,
    cartTotal,
    wishlistCount,
  };

  return (
    <ShopContext.Provider value={value}>
      {children}
    </ShopContext.Provider>
  );
}

export default ShopProvider;
