import { Routes, Route, Link } from "react-router-dom";

import { Toaster } from "react-hot-toast";

import Navbar from "./components/Navbar.jsx";
import ScrollToTop from "./components/ScrollToTop.jsx";

import Home from "./pages/Home.jsx";
import Cart from "./pages/Cart.jsx";
import Wishlist from "./pages/Wishlist.jsx";
import ProductDetails from "./pages/ProductDetails.jsx";

import Footer from "./components/Footer.jsx";

import Login from "./pages/Login.jsx";

import Register from "./pages/Register.jsx";

import Profile from "./pages/Profile.jsx";

import ProtectedRoute from "./components/ProtectedRoute.jsx";

const RecommendationLab = lazy(
  () => import("./pages/RecommendationLab.jsx")
);

import { lazy, Suspense } from "react";

function App() {

  return (

    <div className="min-h-screen bg-gray-50 flex flex-col">

      <ScrollToTop />

      {/* Global Toast Notifications */}

      <Toaster
        position="top-right"
        reverseOrder={false}
        gutter={12}
        containerStyle={{
          top: 100,
          right: 20,
        }}
        toastOptions={{
          duration: 2500,

          style: {
            background: "#ffffff",
            color: "#111827",
            padding: "16px",
            borderRadius: "12px",
            fontSize: "14px",
            fontWeight: "500",
            border: "1px solid #e5e7eb",
          },

          success: {
            iconTheme: {
              primary: "#16a34a",
              secondary: "#ffffff",
            },
          },

          error: {
            iconTheme: {
              primary: "#dc2626",
              secondary: "#ffffff",
            },
          },
        }}
      />


      <Navbar />


      <div className="flex-1">

        <Routes>

          

          <Route
            path="/"
            element={<Home />}
          />

          <Route
  path="/recommendation-lab"
  element={
    <Suspense
      fallback={
        <div className="flex min-h-[60vh] flex-col items-center justify-center gap-4">

          <div
            className="h-10 w-10 animate-spin rounded-full border-4 border-blue-100 border-t-blue-600"
          />

          <p className="text-sm font-medium text-gray-600">
            Loading Recommendation Lab...
          </p>

        </div>
      }
    >
      <RecommendationLab />
    </Suspense>
  }
/>

          <Route
            path="/products/:id"
            element={<ProductDetails />}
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
  path="/login"
  element={<Login />}
/>

<Route
  path="/register"
  element={<Register />}
/>

{/* Protected Customer Routes */}

<Route element={<ProtectedRoute />}>

  <Route
    path="/profile"
    element={<Profile />}
  />

</Route>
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

      <Footer />

    </div>

  );

}

export default App;