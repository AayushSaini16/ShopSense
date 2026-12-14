import { useState } from "react";

import HeroBanner from "../components/HeroBanner.jsx";
import Categories from "../components/Categories.jsx";

function Home() {

  const [selectedCategory, setSelectedCategory] =
    useState("All");

  return (
    <main>

      <HeroBanner />

      <Categories
        selectedCategory={selectedCategory}
        onSelectCategory={setSelectedCategory}
      />

      <section
        id="products"
        className="max-w-7xl mx-auto px-6 py-8 scroll-mt-24"
      >

        <h2 className="text-2xl font-bold text-gray-900">
          {selectedCategory === "All"
            ? "Trending Products"
            : selectedCategory}
        </h2>

        <p className="text-gray-500 mt-3">
          Products will appear here.
        </p>

      </section>

    </main>
  );
}

export default Home;