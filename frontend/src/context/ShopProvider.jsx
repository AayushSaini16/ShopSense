import { useState, useEffect } from "react";
import ShopContext from "./ShopContext";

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

function ShopProvider({ children }) {

  // Cart state
  const [cart, setCart] = useState(() => {
    return loadStoredItems("shopsense_cart");
  });

  // Wishlist state
  const [wishlist, setWishlist] = useState(() => {
    return loadStoredItems("shopsense_wishlist");
  });

  // Save cart to localStorage
  useEffect(() => {
    try {
      localStorage.setItem(
        "shopsense_cart",
        JSON.stringify(cart)
      );
    } catch (error) {
      console.error("Unable to save cart:", error);
    }
  }, [cart]);

  // Save wishlist to localStorage
  useEffect(() => {
    try {
      localStorage.setItem(
        "shopsense_wishlist",
        JSON.stringify(wishlist)
      );
    } catch (error) {
      console.error("Unable to save wishlist:", error);
    }
  }, [wishlist]);

  // Add product to cart
  function addToCart(product, quantity = 1) {

  if (!Number.isSafeInteger(quantity) || quantity < 1) {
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

}

  // Remove product from cart
  function removeFromCart(productId) {

    setCart((prevCart) =>
      prevCart.filter((item) => item.id !== productId)
    );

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

    setCart((prevCart) =>
      prevCart
        .map((item) =>
          item.id === productId
            ? { ...item, quantity: item.quantity - 1 }
            : item
        )
        .filter((item) => item.quantity > 0)
    );

  }

  // Clear entire cart
  function clearCart() {
    setCart([]);
  }

  // Toggle wishlist
  function toggleWishlist(product) {

    setWishlist((prevWishlist) => {

      const alreadyExists = prevWishlist.some(
        (item) => item.id === product.id
      );

      if (alreadyExists) {
        return prevWishlist.filter(
          (item) => item.id !== product.id
        );
      }

      return [...prevWishlist, product];

    });

  }

  // Check whether product is wishlisted
  function isWishlisted(productId) {

    return wishlist.some(
      (item) => item.id === productId
    );

  }

  // Total number of items
  const cartCount = cart.reduce(
    (total, item) => total + item.quantity,
    0
  );

  // Total cart price
  const cartTotal = cart.reduce(
    (total, item) => total + item.price * item.quantity,
    0
  );

  // Wishlist count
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