import { useState } from "react";

import {
  Link,
  Navigate,
} from "react-router-dom";

import {
  Mail,
  User,
  Loader2,
  AlertCircle,
} from "lucide-react";

import useAuth from "../hooks/useAuth.js";

import useDocumentTitle from "../hooks/useDocumentTitle.js";

import AuthLayout from "../components/AuthLayout.jsx";

import PasswordInput from "../components/PasswordInput.jsx";

import PasswordStrength from "../components/PasswordStrength.jsx";


function Register() {

  useDocumentTitle("Create Account");

  const {
    register,
    login,
    isAuthenticated,
  } = useAuth();


  const [name, setName] = useState("");

  const [email, setEmail] = useState("");

  const [password, setPassword] = useState("");

  const [confirmPassword, setConfirmPassword] =
    useState("");

  const [submitting, setSubmitting] =
    useState(false);

  const [error, setError] = useState("");

  const [accountCreated, setAccountCreated] =
    useState(false);


  if (isAuthenticated) {

    return <Navigate to="/" replace />;

  }


  async function handleSubmit(event) {

    event.preventDefault();

    if (submitting || accountCreated) {
      return;
    }

    setError("");


    if (name.trim().length < 2) {

      setError(
        "Name must contain at least 2 characters."
      );

      return;
    }


    if (password.length < 15) {

      setError(
        "Password must contain at least 15 characters."
      );

      return;
    }


    if (!password.trim()) {

      setError(
        "Password cannot contain only spaces."
      );

      return;
    }


    if (password !== confirmPassword) {

      setError("Passwords do not match.");

      return;
    }


    setSubmitting(true);

    let created = false;


    try {

      await register({
        name: name.trim(),
        email: email.trim(),
        password,
      });

      created = true;

      setAccountCreated(true);


      // Automatically login after registration

      await login({
        email: email.trim(),
        password,
      });

    } catch (error) {

      if (created) {

        setError(
          "Account created successfully. Please sign in to continue."
        );

      } else if (error.status === 409) {

        setError(
          "Unable to register with these details. Try signing in."
        );

      } else if (error.status === 422) {

        setError(
          "Please check your name, email and password."
        );

      } else {

        setError(
          "Unable to complete registration. Please try again."
        );

      }

    } finally {

      setSubmitting(false);

    }

  }


  return (

    <AuthLayout
      title="Create your account"
      subtitle="Join ShopSense and start exploring."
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


        {/* Name */}

        <div>

          <label
            htmlFor="register-name"
            className="block text-sm font-medium
            text-gray-700 mb-2"
          >

            Full name

          </label>

          <div className="relative">

            <User
              size={19}
              className="absolute left-4 top-1/2
              -translate-y-1/2 text-gray-400"
            />

            <input
              id="register-name"
              name="name"
              type="text"
              value={name}
              onChange={(event) =>
                setName(event.target.value)
              }
              placeholder="Enter your full name"
              autoComplete="name"
              minLength={2}
              maxLength={100}
              required
              className="w-full border border-gray-300
              rounded-xl py-3.5 pl-12 pr-4 outline-none
              focus:ring-2 focus:ring-blue-500
              focus:border-blue-500 transition"
            />

          </div>

        </div>


        {/* Email */}

        <div>

          <label
            htmlFor="register-email"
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
              id="register-email"
              type="email"
              name="email"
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

        <div>

          <PasswordInput
            id="register-password"
            label="Password"
            value={password}
            onChange={(event) =>
              setPassword(event.target.value)
            }
            placeholder="Create a password"
            autoComplete="new-password"
            minLength={15}
          />

          <PasswordStrength password={password} />

        </div>


        {/* Confirm Password */}

        <div>

          <PasswordInput
            id="confirm-password"
            label="Confirm password"
            value={confirmPassword}
            onChange={(event) =>
              setConfirmPassword(event.target.value)
            }
            placeholder="Enter your password again"
            autoComplete="new-password"
            minLength={15}
          />

          {confirmPassword &&
            password !== confirmPassword && (

              <p className="text-red-500 text-xs mt-2">

                Passwords do not match.

              </p>

            )}

        </div>


        {/* Register Button */}

        <button
          type="submit"
          disabled={submitting || accountCreated}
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

          {submitting
            ? "Creating account..."
            : accountCreated
            ? "Account created"
            : "Create Account"}

        </button>

      </form>


      {/* Login Link */}

      <p className="text-center text-sm
      text-gray-600 mt-7">

        Already have an account?{" "}

        <Link
          to="/login"
          className="text-blue-600 font-semibold
          hover:underline"
        >

          Sign in

        </Link>

      </p>

    </AuthLayout>

  );

}

export default Register;