const STORAGE_KEY = "shopsense_recently_viewed";

const MAX_HISTORY = 10;


// Read recently viewed product IDs

function getRecentlyViewed() {

  try {

    const storedHistory =
      localStorage.getItem(STORAGE_KEY);

    if (!storedHistory) {
      return [];
    }

    const parsedHistory = JSON.parse(storedHistory);

    if (!Array.isArray(parsedHistory)) {
      return [];
    }

    return [
      ...new Set(
        parsedHistory.filter(
          (id) => Number.isSafeInteger(id) && id > 0
        )
      ),
    ].slice(0, MAX_HISTORY);

  } catch {

    return [];

  }

}


// Save a viewed product

function addRecentlyViewed(productId) {

  if (
    !Number.isSafeInteger(productId) ||
    productId < 1
  ) {
    return;
  }

  try {

    const history = getRecentlyViewed();

    const updatedHistory = [
      productId,
      ...history.filter((id) => id !== productId),
    ].slice(0, MAX_HISTORY);

    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify(updatedHistory)
    );

  } catch (error) {

    console.error(
      "Unable to save viewing history:",
      error
    );

  }

}


// Clear browsing history

function clearRecentlyViewed() {

  try {

    localStorage.removeItem(STORAGE_KEY);

    return true;

  } catch (error) {

    console.error(
      "Unable to clear viewing history:",
      error
    );

    return false;

  }

}


export {
  getRecentlyViewed,
  addRecentlyViewed,
  clearRecentlyViewed,
};