import { useContext } from "react";
import ShopContext from "../context/ShopContext";

function useShop() {

  const context = useContext(ShopContext);

  if (context === null) {
    throw new Error(
      "useShop must be used inside ShopProvider"
    );
  }

  return context;
}

export default useShop;