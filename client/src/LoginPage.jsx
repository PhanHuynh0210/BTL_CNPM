import React from "react";
import { useNavigate } from "react-router-dom";
import logo from "./assets/HCMUT.png";

const LoginPage = () => {
  const navigate = useNavigate();

  const handleStudentLogin = () => {
    navigate("/logininfo");
  };

  const handleAdminLogin = () => {
    window.open("http://localhost:8080/", "_blank");
  };

  return (
    <div className="login-container">
      {/* Login Card */}
      <div className="login-card animate-fade-in">
        {/* Header */}
        <div className="login-header">
          <img src={logo} alt="HCMUT Logo" className="login-logo" />
          <h1 className="login-title">Đăng nhập</h1>
          <p className="login-subtitle">Hệ thống quản lý phòng học HCMUT</p>
        </div>

        {/* Login Options */}
        <div className="space-y-3">
          <button onClick={handleStudentLogin} className="btn btn-primary">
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
                d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"
              />
            </svg>
            Tài khoản HCMUT
          </button>

          <div className="divider">
            <span>hoặc</span>
          </div>

          <button onClick={handleAdminLogin} className="btn btn-secondary">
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
                d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"
              />
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"
              />
            </svg>
            Quản trị viên
          </button>
        </div>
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

export default LoginPage;
