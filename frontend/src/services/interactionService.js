import { authenticatedRequest } from "./authService.js";

const INTERACTION_EVENT = "shopsense:interaction";


export async function recordInteraction(
  productId,
  interactionType
) {

  try {

    const response = await authenticatedRequest(
      "/interactions",
      {
        method: "POST",

        body: JSON.stringify({
          product_id: productId,
          interaction_type: interactionType,
        }),
      }
    );

    window.dispatchEvent(
      new Event(INTERACTION_EVENT)
    );

    return response;

  } catch (error) {

    console.warn(
      "Unable to record product interaction:",
      error.message
    );

    return null;

  }

}


export function subscribeToInteractions(callback) {

  window.addEventListener(
    INTERACTION_EVENT,
    callback
  );

  return () => {

    window.removeEventListener(
      INTERACTION_EVENT,
      callback
    );

  };

}