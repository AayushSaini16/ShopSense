function PasswordStrength({ password }) {

  if (!password) {
    return null;
  }

  let score = 0;

  if (password.length >= 15) score++;

  if (password.length >= 20) score++;

  if (
    /[a-z]/.test(password) &&
    /[A-Z]/.test(password)
  ) {
    score++;
  }

  if (/[0-9]/.test(password)) score++;

  if (/[^a-zA-Z0-9]/.test(password)) score++;


  const strength =
    password.length < 15
      ? {
          label: "Too short",
          color: "bg-red-500",
          text: "text-red-600",
          bars: 1,
        }
      : score <= 2
      ? {
          label: "Fair",
          color: "bg-orange-500",
          text: "text-orange-600",
          bars: 2,
        }
      : score <= 4
      ? {
          label: "Good",
          color: "bg-blue-500",
          text: "text-blue-600",
          bars: 3,
        }
      : {
          label: "Strong",
          color: "bg-green-500",
          text: "text-green-600",
          bars: 4,
        };


  return (

    <div className="mt-3">

      <div className="flex gap-2">

        {[1, 2, 3, 4].map((bar) => (

          <div
            key={bar}
            className={
              `h-1.5 flex-1 rounded-full transition ${
                bar <= strength.bars
                  ? strength.color
                  : "bg-gray-200"
              }`
            }
          />

        ))}

      </div>

      <div className="flex justify-between mt-2 text-xs">

        <span className="text-gray-500">
          Minimum 15 characters
        </span>

        <span className={strength.text}>
          {strength.label}
        </span>

      </div>

    </div>

  );

}

export default PasswordStrength;