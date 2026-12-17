import {
  useEffect,
  useState,
} from "react";

import {
  useLocation,
  useNavigate,
} from "react-router-dom";

import {
  Mail,
  Calendar,
  ShieldCheck,
  LogOut,
  Clock,
  Loader2,
  User,
} from "lucide-react";

import toast from "react-hot-toast";

import useAuth from "../hooks/useAuth.js";

import useDocumentTitle from "../hooks/useDocumentTitle.js";

import {
  getActiveSessions,
} from "../services/authService.js";


function formatDate(value) {

  return new Date(value).toLocaleString(
    "en-IN",
    {
      dateStyle: "medium",
      timeStyle: "short",
    }
  );

}


function Profile() {

  useDocumentTitle("My Profile");

  const {
    user,
    isAdmin,
    logoutAll,
  } = useAuth();

  const navigate = useNavigate();

  const location = useLocation();

  const [sessions, setSessions] = useState([]);

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState("");

  const [loggingOut, setLoggingOut] =
    useState(false);

  const [retryCount, setRetryCount] =
    useState(0);

  const [confirmLogout, setConfirmLogout] =
    useState(false);


  // Retrieve active sessions

  useEffect(() => {

    let active = true;

    async function loadSessions() {

      try {

        const data = await getActiveSessions();

        if (active) {

          setSessions(data);

          setError("");

        }

      } catch {

        if (active) {

          setError(
            "Unable to load active sessions."
          );

        }

      } finally {

        if (active) {

          setLoading(false);

        }

      }

    }

    loadSessions();

    return () => {
      active = false;
    };

  }, [retryCount]);


  // Scroll to sessions section

  useEffect(() => {

    if (location.hash === "#sessions") {

      document
        .getElementById("sessions")
        ?.scrollIntoView({
          behavior: "smooth",
        });

    }

  }, [location.hash]);


  function retrySessions() {

    setLoading(true);

    setError("");

    setRetryCount((previous) => previous + 1);

  }


  async function handleLogoutAll() {

    setLoggingOut(true);

    try {

      await logoutAll();

      toast.success(
        "All refresh sessions revoked."
      );

    } catch {

      toast.error(
        "Could not confirm logout from all devices."
      );

    } finally {

      navigate("/login", { replace: true });

      setLoggingOut(false);

    }

  }


  if (!user) {
    return null;
  }


  return (

    <main className="max-w-5xl mx-auto px-6 py-10">

      <h1 className="text-3xl font-bold text-gray-900">

        My Account

      </h1>

      <p className="text-gray-500 mt-2 mb-8">

        Manage your personal information and account sessions.

      </p>


      {/* Profile Header */}

      <section className="bg-gradient-to-r
      from-blue-700 to-indigo-600
      rounded-3xl p-7 sm:p-10 text-white">

        <div className="flex flex-wrap
        items-center gap-6">

          <div className="h-24 w-24 rounded-full
          bg-white text-blue-600 flex items-center
          justify-center text-4xl font-bold">

            {user.name.charAt(0).toUpperCase()}

          </div>

          <div className="min-w-0">

            <h2 className="text-3xl font-bold break-words">

              {user.name}

            </h2>

            <p className="text-blue-100 mt-2 break-all">

              {user.email}

            </p>

            <span className="inline-flex items-center
            gap-2 bg-white/20 rounded-full
            px-4 py-1.5 mt-4 text-sm">

              <ShieldCheck size={16} />

              {isAdmin ? "Administrator" : "Customer"}

            </span>

          </div>

        </div>

      </section>


      {/* Account Information */}

      <section className="mt-8 bg-white
      rounded-2xl border border-gray-200 p-7">

        <h2 className="text-xl font-semibold
        text-gray-900 mb-6">

          Account Information

        </h2>


        <div className="grid grid-cols-1
        sm:grid-cols-2 gap-7">

          <div className="flex items-start gap-4">

            <User size={22} className="text-blue-600" />

            <div>

              <p className="text-sm text-gray-500">
                Full Name
              </p>

              <p className="font-medium mt-1 break-words">
                {user.name}
              </p>

            </div>

          </div>


          <div className="flex items-start gap-4">

            <Mail
              size={22}
              className="text-blue-600 shrink-0"
            />

            <div className="min-w-0">

              <p className="text-sm text-gray-500">
                Email Address
              </p>

              <p className="font-medium mt-1 break-all">
                {user.email}
              </p>

            </div>

          </div>


          <div className="flex items-start gap-4">

            <Calendar
              size={22}
              className="text-blue-600"
            />

            <div>

              <p className="text-sm text-gray-500">
                Member Since
              </p>

              <p className="font-medium mt-1">

                {new Date(
                  user.created_at
                ).toLocaleDateString("en-IN", {
                  day: "numeric",
                  month: "long",
                  year: "numeric",
                })}

              </p>

            </div>

          </div>


          <div className="flex items-start gap-4">

            <ShieldCheck
              size={22}
              className="text-blue-600"
            />

            <div>

              <p className="text-sm text-gray-500">
                Account Status
              </p>

              <span className="inline-block mt-1
              bg-green-100 text-green-700
              px-3 py-1 rounded-full text-sm">

                {user.is_active ? "Active" : "Inactive"}

              </span>

            </div>

          </div>

        </div>

      </section>


      {/* Active Sessions */}

      <section
        id="sessions"
        className="mt-8 bg-white rounded-2xl
        border border-gray-200 p-7 scroll-mt-32"
      >

        <div className="flex flex-wrap items-center
        justify-between gap-4 mb-6">

          <div>

            <h2 className="text-xl font-semibold
            text-gray-900">

              Active Sessions

            </h2>

            <p className="text-sm text-gray-500 mt-2">

              Sessions currently eligible for renewal.

            </p>

          </div>


          {!loading && !error && (

            <span className="bg-blue-50
            text-blue-700 px-4 py-2
            text-sm rounded-full font-medium">

              {sessions.length} active

            </span>

          )}

        </div>


        {loading ? (

          <div className="flex items-center
          justify-center py-10">

            <Loader2
              size={28}
              className="animate-spin text-blue-600"
            />

          </div>

        ) : error ? (

          <div className="text-center py-8">

            <p className="text-red-600">{error}</p>

            <button
              type="button"
              onClick={retrySessions}
              className="mt-3 text-blue-600
              font-medium hover:underline cursor-pointer"
            >

              Try Again

            </button>

          </div>

        ) : sessions.length === 0 ? (

          <p className="text-gray-500 py-6 text-center">

            No active refresh sessions.

          </p>

        ) : (

          <div className="space-y-4">

            {sessions.map((session, index) => (

              <div
                key={session.family_id}
                className="flex items-start gap-4
                border border-gray-200 rounded-xl p-5"
              >

                <div className="p-3 bg-blue-50
                rounded-xl text-blue-600">

                  <Clock size={22} />

                </div>

                <div>

                  <h3 className="font-semibold
                  text-gray-900">

                    Session {index + 1}

                  </h3>

                  <p className="text-sm text-gray-500 mt-2">

                    Last renewed{" "}
                    {formatDate(session.last_issued_at)}

                  </p>

                  <p className="text-sm text-gray-500 mt-1">

                    Expires{" "}
                    {formatDate(session.expires_at)}

                  </p>

                </div>

              </div>

            ))}

          </div>

        )}


        {/* Logout All Devices */}

        <div className="mt-7 pt-6 border-t
        border-gray-100">

          {!confirmLogout ? (

            <button
              type="button"
              onClick={() => setConfirmLogout(true)}
              className="flex items-center gap-2
              bg-red-50 text-red-600 font-medium
              px-5 py-3 rounded-xl hover:bg-red-100
              transition cursor-pointer"
            >

              <LogOut size={19} />

              Logout from all devices

            </button>

          ) : (

            <div className="bg-red-50 rounded-xl p-5">

              <p className="text-red-800 font-medium">

                End all refresh sessions?

              </p>

              <p className="text-sm text-red-700 mt-2">

                Other devices may remain signed in until
                their current access tokens expire.

              </p>

              <div className="flex gap-3 mt-4">

                <button
                  type="button"
                  disabled={loggingOut}
                  onClick={handleLogoutAll}
                  className="bg-red-600 text-white
                  px-5 py-2.5 rounded-lg cursor-pointer
                  disabled:opacity-50"
                >

                  {loggingOut
                    ? "Logging out..."
                    : "Confirm Logout"}

                </button>

                <button
                  type="button"
                  disabled={loggingOut}
                  onClick={() => setConfirmLogout(false)}
                  className="bg-white text-gray-700
                  px-5 py-2.5 rounded-lg
                  border border-gray-200 cursor-pointer"
                >

                  Cancel

                </button>

              </div>

            </div>

          )}

        </div>

      </section>

    </main>

  );

}

export default Profile;