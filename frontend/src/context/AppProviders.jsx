import AuthProvider from "./AuthProvider.jsx";

import ShopProvider from "./ShopProvider.jsx";

import useAuth from "../hooks/useAuth.js";


function CustomerShopProvider({ children }) {

  const {
    user,
    loading,
    sessionError,
    restoreSession,
  } = useAuth();


  if (loading) {

    return (

      <div
        role="status"
        className="min-h-screen flex flex-col
        items-center justify-center bg-gray-50"
      >

        <h1 className="text-4xl font-bold tracking-tight">

          <span className="text-blue-600">
            Shop
          </span>

          <span className="text-gray-900">
            Sense
          </span>

        </h1>

        <div className="mt-8 h-10 w-10 rounded-full
        border-4 border-blue-100 border-t-blue-600
        motion-safe:animate-spin" />

        <p className="mt-4 text-sm text-gray-500">

          Loading your shopping experience...

        </p>

      </div>

    );

  }


  return (

    <>

      {sessionError && (

        <div
          role="alert"
          className="bg-amber-50 text-amber-800
          text-sm text-center py-3 px-4"
        >

          {sessionError}

          <button
            type="button"
            onClick={restoreSession}
            className="ml-3 font-semibold
            underline cursor-pointer"
          >

            Retry

          </button>

        </div>

      )}


      <ShopProvider
        key={user?.id ?? "guest"}
        userId={user?.id ?? null}
      >

        {children}

      </ShopProvider>

    </>

  );

}


function AppProviders({ children }) {

  return (

    <AuthProvider>

      <CustomerShopProvider>

        {children}

      </CustomerShopProvider>

    </AuthProvider>

  );

}


export default AppProviders;