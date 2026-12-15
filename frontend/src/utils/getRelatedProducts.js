function calculateSimilarity(
  currentProduct,
  candidateProduct
) {

  // Category similarity

  const categorySimilarity =
    currentProduct.category === candidateProduct.category
      ? 1
      : 0;

  // Brand similarity

  const brandSimilarity =
    currentProduct.brand === candidateProduct.brand
      ? 1
      : 0;

  // Price similarity

  const maxPrice = Math.max(
    currentProduct.price,
    candidateProduct.price
  );

  const priceDifference = Math.abs(
    currentProduct.price - candidateProduct.price
  );

  const priceSimilarity =
    maxPrice === 0
      ? 1
      : 1 - priceDifference / maxPrice;

  // Normalize rating

  const normalizedRating =
    candidateProduct.rating / 5;

  // Weighted relevance score

  const score =
    0.50 * categorySimilarity +
    0.25 * brandSimilarity +
    0.20 * priceSimilarity +
    0.05 * normalizedRating;

  return score;

}


function getRelatedProducts(
  currentProduct,
  products,
  limit = 4
) {

  // Exclude current product and unrelated candidates

  const candidates = products.filter(
    (product) =>
      product.id !== currentProduct.id &&
      (
        product.category === currentProduct.category ||
        product.brand === currentProduct.brand
      )
  );

  // Calculate relevance scores

  const scoredProducts = candidates.map(
    (product) => {

      return {

        product,

        score: calculateSimilarity(
          currentProduct,
          product
        ),

      };

    }
  );

  // Sort by descending relevance score

  scoredProducts.sort((a, b) => {

    if (b.score !== a.score) {
      return b.score - a.score;
    }

    return a.product.id - b.product.id;

  });

  // Return Top-K products

  return scoredProducts
    .slice(0, limit)
    .map((item) => item.product);

}

export { calculateSimilarity };

export default getRelatedProducts;