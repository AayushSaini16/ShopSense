import { Link } from "react-router-dom";

import {
  ShoppingBag,
  Heart,
  Sparkles,
  ShieldCheck,
} from "lucide-react";


function AuthLayout({
  title,
  subtitle,
  children,
}) {

  return (

    <main className="min-h-[80vh] bg-gray-50
    flex items-center justify-center px-4 py-12">

      <div className="w-full max-w-5xl bg-white
      rounded-3xl shadow-lg border border-gray-100
      overflow-hidden grid lg:grid-cols-2">


        {/* Branding Section */}

        <div className="hidden lg:flex flex-col
        justify-between bg-gradient-to-br
        from-blue-700 via-blue-600 to-indigo-700
        text-white p-12">

          <div>

            <Link
              to="/"
              className="flex items-center gap-3"
            >

              <ShoppingBag size={34} />

              <span className="text-3xl font-bold">
                ShopSense
              </span>

            </Link>

          </div>


          <div className="my-16">

            <h1 className="text-4xl font-bold
            leading-tight">

              Smart shopping.
              <br />
              Made personal.

            </h1>

            <p className="text-blue-100 mt-5
            text-lg leading-relaxed">

              Discover products you love and keep
              your favourite finds in one place.

            </p>


            <div className="space-y-6 mt-10">

              <div className="flex items-center gap-4">

                <div className="bg-white/15 p-3 rounded-xl">
                  <Sparkles size={23} />
                </div>

                <span>Discover related products</span>

              </div>


              <div className="flex items-center gap-4">

                <div className="bg-white/15 p-3 rounded-xl">
                  <Heart size={23} />
                </div>

                <span>Save your favourite products</span>

              </div>


              <div className="flex items-center gap-4">

                <div className="bg-white/15 p-3 rounded-xl">
                  <ShieldCheck size={23} />
                </div>

                <span>Manage your account and sessions</span>

              </div>

            </div>

          </div>


          <p className="text-sm text-blue-100">

            © {new Date().getFullYear()} ShopSense

          </p>

        </div>


        {/* Authentication Form */}

        <div className="p-7 sm:p-10 lg:p-12">

          <Link
            to="/"
            className="lg:hidden inline-block
            text-3xl font-bold mb-8"
          >

            <span className="text-blue-600">
              Shop
            </span>

            <span className="text-gray-900">
              Sense
            </span>

          </Link>


          <h2 className="text-3xl font-bold
          text-gray-900">

            {title}

          </h2>

          <p className="text-gray-500 mt-3 mb-8">

            {subtitle}

          </p>


          {children}

        </div>

      </div>

    </main>

  );

}

export default AuthLayout;