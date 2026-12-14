import { Routes, Route, Link } from "react-router-dom";

import Navbar from "./components/Navbar.jsx";

import Home from "./pages/Home.jsx";
import Cart from "./pages/Cart.jsx";
import Wishlist from "./pages/Wishlist.jsx";

function App() {

  return (
    <div className="min-h-screen bg-gray-50">

      <Navbar />

      <Routes>

        <Route
          path="/"
          element={<Home />}
        />

        <Route
          path="/cart"
          element={<Cart />}
        />

        <Route
          path="/wishlist"
          element={<Wishlist />}
        />

        <Route
          path="*"
          element={
            <main className="text-center py-24 px-6">

              <h1 className="text-6xl font-bold text-blue-600">
                404
              </h1>

              <p className="text-xl mt-5 text-gray-600">
                Page not found
              </p>

              <Link
                to="/"
                className="inline-block mt-6 bg-blue-600 text-white px-6 py-3 rounded-xl"
              >
                Return Home
              </Link>

            </main>
          }
        />

      </Routes>

    </div>
  );
}

export default App;