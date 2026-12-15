function calculateDiscount(originalPrice, price) {

  if (originalPrice <= 0 || price >= originalPrice) {
    return 0;
  }

  return Math.round(
    ((originalPrice - price) / originalPrice) * 100
  );

}

export default calculateDiscount;