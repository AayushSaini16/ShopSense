import { useEffect, useState } from "react";

import {
  useLocation,
  useNavigate,
  useSearchParams,
} from "react-router-dom";

import { Search, X } from "lucide-react";

function SearchBar() {

  const [searchParams, setSearchParams] =
    useSearchParams();

  const navigate = useNavigate();

  const location = useLocation();

  const currentQuery = searchParams.get("q") || "";

  const [draft, setDraft] = useState(null);

  const search = draft ?? currentQuery;

  // Update the URL whenever the user types

  function handleChange(event) {

    const value = event.target.value;

    setDraft(value);

    const params = new URLSearchParams(
      location.pathname === "/"
        ? searchParams
        : undefined
    );

    if (value.trim()) {
      params.set("q", value);
    } else {
      params.delete("q");
    }

    params.delete("page");

    if (location.pathname === "/") {

      setSearchParams(params, {
        replace: true,
      });

    } else if (value.trim()) {

      navigate({
        pathname: "/",
        search: params.toString(),
      });

    }

  }

  // Clear temporary input when browser history changes

  useEffect(() => {

    function handleHistoryChange() {
      setDraft(null);
    }

    window.addEventListener("popstate", handleHistoryChange);

    return () => {
      window.removeEventListener(
        "popstate",
        handleHistoryChange
      );
    };

  }, []);

  // Clear search

  function clearSearch() {

    setDraft(null);

    const params = new URLSearchParams(searchParams);

    params.delete("q");

    params.delete("page");

    setSearchParams(params, {
      replace: true,
    });

  }

  // Search on pressing Enter

  function handleSubmit(event) {

    event.preventDefault();

    const params = new URLSearchParams(
      location.pathname === "/"
        ? searchParams
        : undefined
    );

    if (search.trim()) {
      params.set("q", search.trim());
    } else {
      params.delete("q");
    }

    params.delete("page");

    setDraft(null);

    navigate({
      pathname: "/",
      search: params.toString(),
    });

  }

  return (

    <form
      onSubmit={handleSubmit}
      role="search"
      className="relative w-full"
    >

      <Search
        size={20}
        className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400"
      />

      <input
        type="text"
        value={search}
        onChange={handleChange}
        onBlur={() => setDraft(null)}
        placeholder="Search for products, brands and more..."
        aria-label="Search products"
        className="w-full bg-gray-100 border border-transparent rounded-full py-3 pl-12 pr-12 outline-none focus:ring-2 focus:ring-blue-500 focus:bg-white transition"
      />

      {search && (

        <button
          type="button"
          onClick={clearSearch}
          aria-label="Clear search"
          className="absolute right-4 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-900 cursor-pointer"
        >

          <X size={18} />

        </button>

      )}

    </form>

  );
}

export default SearchBar;