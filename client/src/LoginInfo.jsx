import { useNavigate } from "react-router-dom";
import { useState } from "react";
import logo from "./assets/HCMUT.png";

const LoginInfo = () => {
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [errorMessage, setErrorMessage] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setErrorMessage("");
    setIsLoading(true);

    try {
      const res = await fetch("http://localhost:8080/api/v1/login", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          username,
          password,
        }),
      });

      if (!res.ok) {
        setErrorMessage("Sai tài khoản hoặc mật khẩu!");
        setIsLoading(false);
        return;
      }

      const data = await res.json();
      localStorage.setItem("access_token", data.access_token);
      localStorage.setItem("user_info", JSON.stringify(data.user));
      navigate("/main");
    } catch (error) {
      setErrorMessage("Đã có lỗi xảy ra. Vui lòng thử lại!");
      setIsLoading(false);
    }
  };

  const handleBack = () => {
    navigate("/");
  };

  return (
    <div className="login-container">
      {/* Login Card */}
      <div className="login-card animate-fade-in">
        {/* Header */}
        <div className="login-header">
          <img src={logo} alt="HCMUT Logo" className="login-logo" />
          <h1 className="login-title">Đăng nhập</h1>
          <p className="login-subtitle">Nhập thông tin tài khoản HCMUT của bạn</p>
        </div>

        {/* Error Message */}
        {errorMessage && <div className="alert alert-error">{errorMessage}</div>}

        {/* Login Form */}
        <form onSubmit={handleLogin}>
          <div className="form-group">
            <label htmlFor="username" className="form-label">
              Tên đăng nhập
            </label>
            <input
              type="text"
              id="username"
              name="username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="Nhập tên đăng nhập"
              className="form-input"
              required
              autoComplete="username"
            />
          </div>

          <div className="form-group">
            <label htmlFor="password" className="form-label">
              Mật khẩu
            </label>
            <input
              type="password"
              id="password"
              name="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Nhập mật khẩu"
              className="form-input"
              required
              autoComplete="current-password"
            />
          </div>

          <div className="space-y-3 mt-6">
            <button
              type="submit"
              className="btn btn-primary"
              disabled={isLoading}
            >
              {isLoading ? (
                <>
                  <svg
                    className="w-5 h-5 animate-spin"
                    fill="none"
                    viewBox="0 0 24 24"
                  >
                    <circle
                      className="opacity-25"
                      cx="12"
                      cy="12"
                      r="10"
                      stroke="currentColor"
                      strokeWidth="4"
                    />
                    <path
                      className="opacity-75"
                      fill="currentColor"
                      d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                    />
                  </svg>
                  Đang đăng nhập...
                </>
              ) : (
                <>
                  <svg
                    className="w-5 h-5"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M11 16l-4-4m0 0l4-4m-4 4h14m-5 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h7a3 3 0 013 3v1"
                    />
                  </svg>
                  Đăng nhập
                </>
              )}
            </button>

            <button
              type="button"
              onClick={handleBack}
              className="btn btn-secondary"
            >
              <svg
                className="w-5 h-5"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M10 19l-7-7m0 0l7-7m-7 7h18"
                />
              </svg>
              Quay lại
            </button>
          </div>
        </form>
      </div>

      {/* Footer */}
      <div className="login-footer">
        <div className="footer-content">
          <p className="footer-title">Hỗ trợ kỹ thuật</p>
          <p className="footer-text">
            Trung tâm Dữ liệu & Công nghệ Thông tin, Phòng 109A5
            <br />
            Email:{" "}
            <a href="mailto:dl-cntt@hcmut.edu.vn" className="footer-link">
              dl-cntt@hcmut.edu.vn
            </a>{" "}
            | ĐT: (84-8) 38647256 - 5200
          </p>
        </div>
      </div>
    </div>
  );
};

export default LoginInfo;
