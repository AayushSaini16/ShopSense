import calculateDiscount from "./calculateDiscount.js";

function filterProducts(products, filters = {}) {

  const {
    searchQuery = "",
    selectedCategory = "All",
    minPrice = 0,
    maxPrice = Infinity,
    minRating = 0,
    minDiscount = 0,
    sortBy = "default",
  } = filters;

  // Normalize search query

  const normalizedQuery = searchQuery
    .trim()
    .toLowerCase();

  // Split search query into individual words

  const searchTerms = normalizedQuery
    .split(/\s+/)
    .filter(Boolean);

  // Apply all filtering conditions

  const filteredProducts = products.filter((product) => {

    // Category filter

    const matchesCategory =
      selectedCategory === "All" ||
      product.category === selectedCategory;

    // Price filter

    const matchesPrice =
      product.price >= minPrice &&
      product.price <= maxPrice;

    // Rating filter

    const matchesRating =
      product.rating >= minRating;

    // Discount filter

    const discount = calculateDiscount(
      product.originalPrice,
      product.price
    );

    const matchesDiscount =
      discount >= minDiscount;

    // Avoid unnecessary text matching

    if (
      !matchesCategory ||
      !matchesPrice ||
      !matchesRating ||
      !matchesDiscount
    ) {
      return false;
    }

    // Search filter

    const searchableText =
      `${product.name} ${product.brand} ${product.category}`
        .toLowerCase();

    const matchesSearch = searchTerms.every(
      (term) => searchableText.includes(term)
    );

    return matchesSearch;

  });

  // Apply sorting

  switch (sortBy) {

    case "price-asc":

      filteredProducts.sort(
        (a, b) => a.price - b.price
      );

      break;

    case "price-desc":

      filteredProducts.sort(
        (a, b) => b.price - a.price
      );

      break;

    case "rating-desc":

      filteredProducts.sort(
        (a, b) => b.rating - a.rating
      );

      break;

    case "popular":

      filteredProducts.sort(
        (a, b) => b.reviews - a.reviews
      );

      break;

    default:

      break;

  }

  return filteredProducts;

}

export default filterProducts;