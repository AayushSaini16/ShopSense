import {
  useEffect,
  useRef,
  useState,
} from "react";

import { Link, useNavigate } from "react-router-dom";

import {
  User,
  Heart,
  LogOut,
  ChevronDown,
  ShieldCheck,
} from "lucide-react";

import toast from "react-hot-toast";

import useAuth from "../hooks/useAuth.js";


function ProfileDropdown() {

  const {
    user,
    logout,
    isAdmin,
  } = useAuth();

  const navigate = useNavigate();

  const [open, setOpen] = useState(false);

  const [loggingOut, setLoggingOut] =
    useState(false);

  const dropdownRef = useRef(null);

  const buttonRef = useRef(null);


  useEffect(() => {

    if (!open) {
      return;
    }

    function handleOutsideClick(event) {

      if (
        dropdownRef.current &&
        !dropdownRef.current.contains(event.target)
      ) {

        setOpen(false);

      }

    }


    function handleEscape(event) {

      if (event.key === "Escape") {

        setOpen(false);

        buttonRef.current?.focus();

      }

    }


    document.addEventListener(
      "mousedown",
      handleOutsideClick
    );

    document.addEventListener(
      "keydown",
      handleEscape
    );


    return () => {

      document.removeEventListener(
        "mousedown",
        handleOutsideClick
      );

      document.removeEventListener(
        "keydown",
        handleEscape
      );

    };

  }, [open]);


  async function handleLogout() {

    if (loggingOut) {
      return;
    }

    setLoggingOut(true);

    try {

      await logout();

      toast.success("Logged out successfully");

    } catch {

      toast.error(
        "Signed out locally. Server logout could not be confirmed."
      );

    } finally {

      navigate("/", { replace: true });

      setLoggingOut(false);

    }

  }


  if (!user) {
    return null;
  }


  return (

    <div
      ref={dropdownRef}
      className="relative"
    >

      {/* Profile Button */}

      <button
        ref={buttonRef}
        type="button"
        onClick={() => setOpen(!open)}
        aria-expanded={open}
        aria-label="Account menu"
        className="flex items-center gap-2
        rounded-full cursor-pointer
        hover:bg-gray-100 p-1 transition"
      >

        <div className="h-10 w-10 rounded-full
        bg-blue-600 text-white font-semibold
        flex items-center justify-center">

          {user.name.charAt(0).toUpperCase()}

        </div>

        <span className="hidden lg:block
        text-sm font-semibold text-gray-800">

          {user.name.split(" ")[0]}

        </span>

        <ChevronDown
          size={17}
          className={
            `text-gray-500 transition-transform ${
              open ? "rotate-180" : ""
            }`
          }
        />

      </button>


      {/* Dropdown Menu */}

      {open && (

        <div className="absolute right-0 mt-3
        w-72 max-w-[90vw] bg-white rounded-2xl
        shadow-xl border border-gray-200
        overflow-hidden z-50">

          {/* Customer Details */}

          <div className="px-5 py-4 bg-gray-50
          border-b border-gray-100">

            <p className="font-semibold text-gray-900 truncate">

              {user.name}

            </p>

            <p className="text-sm text-gray-500
            mt-1 truncate">

              {user.email}

            </p>

            {isAdmin && (

              <span className="inline-flex items-center
              gap-1 mt-3 text-xs font-medium
              bg-purple-100 text-purple-700
              px-3 py-1 rounded-full">

                <ShieldCheck size={14} />

                Administrator

              </span>

            )}

          </div>


          {/* Navigation Links */}

          <div className="p-2">

            <Link
              to="/profile"
              onClick={() => setOpen(false)}
              className="flex items-center gap-3
              px-4 py-3 text-gray-700
              hover:bg-blue-50 hover:text-blue-600
              rounded-xl transition"
            >

              <User size={19} />

              My Profile

            </Link>


            <Link
              to="/wishlist"
              onClick={() => setOpen(false)}
              className="flex items-center gap-3
              px-4 py-3 text-gray-700
              hover:bg-blue-50 hover:text-blue-600
              rounded-xl transition"
            >

              <Heart size={19} />

              My Wishlist

            </Link>


            <Link
              to="/profile#sessions"
              onClick={() => setOpen(false)}
              className="flex items-center gap-3
              px-4 py-3 text-gray-700
              hover:bg-blue-50 hover:text-blue-600
              rounded-xl transition"
            >

              <ShieldCheck size={19} />

              Active Sessions

            </Link>

          </div>


          {/* Logout */}

          <div className="border-t border-gray-100 p-2">

            <button
              type="button"
              onClick={handleLogout}
              disabled={loggingOut}
              className="w-full flex items-center gap-3
              px-4 py-3 text-red-600 hover:bg-red-50
              rounded-xl transition cursor-pointer
              disabled:opacity-50"
            >

              <LogOut size={19} />

              {loggingOut ? "Logging out..." : "Logout"}

            </button>

          </div>

        </div>

      )}

    </div>

  );

}


export default ProfileDropdown;