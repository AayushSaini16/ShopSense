import { useState } from "react";

import {
  Link,
  Navigate,
  useLocation,
} from "react-router-dom";
import {
  Mail,
  Loader2,
  AlertCircle,
} from "lucide-react";

import useAuth from "../hooks/useAuth.js";

import useDocumentTitle from "../hooks/useDocumentTitle.js";

import AuthLayout from "../components/AuthLayout.jsx";

import PasswordInput from "../components/PasswordInput.jsx";


function Login() {

  useDocumentTitle("Login");

  const location = useLocation();

const from = location.state?.from;

const redirectTo =
  from?.pathname === "/profile"
    ? {
        pathname: "/profile",
        search: from.search || "",
        hash: from.hash || "",
      }
    : "/";

  const {
    login,
    isAuthenticated,
  } = useAuth();


  const [email, setEmail] = useState("");

  const [password, setPassword] = useState("");

  const [submitting, setSubmitting] = useState(false);

  const [error, setError] = useState("");


  if (isAuthenticated) {

  return <Navigate to={redirectTo} replace />;

}


  async function handleSubmit(event) {

    event.preventDefault();

    if (submitting) {
      return;
    }

    setError("");

    setSubmitting(true);

    try {

      await login({
        email: email.trim(),
        password,
      });

    } catch (error) {

      if (error.status === 401) {

        setError("Invalid email or password.");

      } else if (error.status === 422) {

        setError("Please enter valid login details.");

      } else {

        setError(
          "Unable to connect to ShopSense. Please try again."
        );

      }

    } finally {

      setSubmitting(false);

    }

  }


  return (

    <AuthLayout
      title="Welcome back"
      subtitle="Sign in to continue shopping."
    >

      <form
        onSubmit={handleSubmit}
        className="space-y-5"
      >

        {/* Error Message */}

        {error && (

          <div
            role="alert"
            className="flex items-start gap-3
            bg-red-50 text-red-700 text-sm
            p-4 rounded-xl"
          >

            <AlertCircle
              size={19}
              className="shrink-0"
            />

            {error}

          </div>

        )}


        {/* Email */}

        <div>

          <label
            htmlFor="login-email"
            className="block text-sm font-medium
            text-gray-700 mb-2"
          >

            Email address

          </label>

          <div className="relative">

            <Mail
              size={19}
              className="absolute left-4 top-1/2
              -translate-y-1/2 text-gray-400"
            />

            <input
              id="login-email"
              name="email"
              type="email"
              value={email}
              onChange={(event) =>
                setEmail(event.target.value)
              }
              placeholder="you@example.com"
              autoComplete="email"
              maxLength={254}
              required
              className="w-full border border-gray-300
              rounded-xl py-3.5 pl-12 pr-4 outline-none
              focus:ring-2 focus:ring-blue-500
              focus:border-blue-500 transition"
            />

          </div>

        </div>


        {/* Password */}

        <PasswordInput
          id="login-password"
          label="Password"
          value={password}
          onChange={(event) =>
            setPassword(event.target.value)
          }
          placeholder="Enter your password"
          autoComplete="current-password"
        />


        {/* Login Button */}

        <button
          type="submit"
          disabled={submitting}
          className="w-full bg-blue-600
          hover:bg-blue-700 text-white
          font-semibold py-3.5 rounded-xl
          flex items-center justify-center gap-2
          transition disabled:opacity-60
          disabled:cursor-not-allowed cursor-pointer"
        >

          {submitting && (

            <Loader2
              size={20}
              className="animate-spin"
            />

          )}

          {submitting ? "Signing in..." : "Sign In"}

        </button>

      </form>


      {/* Registration Link */}

      <p className="text-center text-sm
      text-gray-600 mt-7">

        Don't have an account?{" "}

        <Link
          to="/register"
          className="text-blue-600 font-semibold
          hover:underline"
        >

          Create account

        </Link>

      </p>

    </AuthLayout>

  );

}

export default Login;