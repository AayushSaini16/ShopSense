function filterProducts(
  products,
  searchQuery = "",
  selectedCategory = "All"
) {

  const normalizedQuery = searchQuery
    .trim()
    .toLowerCase();

  const searchTerms = normalizedQuery
    .split(/\s+/)
    .filter(Boolean);

  return products.filter((product) => {

    const searchableText =
      `${product.name} ${product.brand} ${product.category}`
        .toLowerCase();

    const matchesSearch = searchTerms.every(
      (term) => searchableText.includes(term)
    );

    const matchesCategory =
      selectedCategory === "All" ||
      product.category === selectedCategory;

    return matchesSearch && matchesCategory;

  });

}

export default filterProducts;