import {
  LayoutGrid,
  Laptop,
  Shirt,
  Smartphone,
  Headphones,
  Watch,
  Sofa,
  Dumbbell,
} from "lucide-react";

const categories = [
  {
    id: 1,
    name: "All",
    icon: LayoutGrid,
  },
  {
    id: 2,
    name: "Electronics",
    icon: Laptop,
  },
  {
    id: 3,
    name: "Fashion",
    icon: Shirt,
  },
  {
    id: 4,
    name: "Mobiles",
    icon: Smartphone,
  },
  {
    id: 5,
    name: "Audio",
    icon: Headphones,
  },
  {
    id: 6,
    name: "Watches",
    icon: Watch,
  },
  {
    id: 7,
    name: "Furniture",
    icon: Sofa,
  },
  {
    id: 8,
    name: "Sports",
    icon: Dumbbell,
  },
];

function Categories({ selectedCategory, onSelectCategory }) {
  return (
    <section className="max-w-7xl mx-auto px-6 py-6">

      <h2 className="text-2xl font-bold text-gray-900 mb-6">
        Shop by Category
      </h2>

      <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-4">

        {categories.map((category) => {

          const Icon = category.icon;

          const isSelected = selectedCategory === category.name;

          return (
            <button
              key={category.id}
              onClick={() => onSelectCategory(category.name)}
              aria-pressed={isSelected}
              className={`flex flex-col items-center justify-center
                gap-3 p-5 rounded-2xl border transition-all
                duration-200 cursor-pointer hover:shadow-md
                ${
                  isSelected
                    ? "bg-blue-600 border-blue-600 text-white"
                    : "bg-white border-gray-200 text-gray-700 hover:border-blue-500 hover:text-blue-600"
                }`}
            >
              <Icon size={28} />

              <span className="text-sm font-medium">
                {category.name}
              </span>

            </button>
          );
        })}

      </div>

    </section>
  );
}

export default Categories;