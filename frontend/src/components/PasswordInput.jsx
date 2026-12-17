import { useState } from "react";

import { Eye, EyeOff, Lock } from "lucide-react";


function PasswordInput({
  id,
  label,
  value,
  onChange,
  placeholder,
  autoComplete = "current-password",
  minLength = 1,
}) {

  const [visible, setVisible] = useState(false);

  return (

    <div>

      <label
        htmlFor={id}
        className="block text-sm font-medium
        text-gray-700 mb-2"
      >

        {label}

      </label>

      <div className="relative">

        <Lock
          size={19}
          className="absolute left-4 top-1/2
          -translate-y-1/2 text-gray-400"
        />

        <input
          id={id}
          name={id}
          type={visible ? "text" : "password"}
          value={value}
          onChange={onChange}
          placeholder={placeholder}
          autoComplete={autoComplete}
          minLength={minLength}
          maxLength={128}
          required
          className="w-full border border-gray-300
          rounded-xl py-3.5 pl-12 pr-12 outline-none
          focus:ring-2 focus:ring-blue-500
          focus:border-blue-500 transition"
        />

        <button
          type="button"
          onClick={() => setVisible(!visible)}
          aria-label={
            visible ? "Hide password" : "Show password"
          }
          aria-pressed={visible}
          className="absolute right-4 top-1/2
          -translate-y-1/2 text-gray-500
          hover:text-blue-600 cursor-pointer"
        >

          {visible
            ? <EyeOff size={20} />
            : <Eye size={20} />
          }

        </button>

      </div>

    </div>

  );

}

export default PasswordInput;