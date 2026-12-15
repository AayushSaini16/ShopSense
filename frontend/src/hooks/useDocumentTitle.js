import { useEffect } from "react";


function useDocumentTitle(title) {

  useEffect(() => {

    const previousTitle = document.title;

    document.title = title
      ? `${title} | ShopSense`
      : "ShopSense | Smart Shopping";

    return () => {

      document.title = previousTitle;

    };

  }, [title]);

}

export default useDocumentTitle;