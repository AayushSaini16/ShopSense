import {
  Navigate,
  Outlet,
  useLocation,
} from "react-router-dom";

import useAuth from "../hooks/useAuth.js";


function ProtectedRoute() {

  const {
    isAuthenticated,
    loading,
    sessionError,
    restoreSession,
  } = useAuth();

  const location = useLocation();


  if (loading) {

    return (

      <div className="flex justify-center py-24">

        <div className="h-10 w-10 rounded-full
        border-4 border-blue-100 border-t-blue-600
        animate-spin" />

      </div>

    );

  }


  if (sessionError) {

    return (

      <div className="text-center py-24">

        <p className="text-gray-600">

          Unable to verify your account.

        </p>

        <button
          type="button"
          onClick={restoreSession}
          className="mt-4 bg-blue-600 text-white
          px-5 py-3 rounded-xl cursor-pointer"
        >

          Try Again

        </button>

      </div>

    );

  }


  if (!isAuthenticated) {

    return (

      <Navigate
        to="/login"
        state={{ from: location }}
        replace
      />

    );

  }


  return <Outlet />;

}


export default ProtectedRoute;