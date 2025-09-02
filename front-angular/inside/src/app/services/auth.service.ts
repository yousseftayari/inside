import { Injectable } from '@angular/core';
import { BehaviorSubject, Observable } from 'rxjs';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { tap } from 'rxjs/operators';
import { Router } from '@angular/router'; // <-- import Router
interface LoginResponse {
  token: string; // supposons que ton backend renvoie un JWT
  username: string;
}

interface RegisterResponse {
  message: string;
  token?: string; // Token optionnel pour la connexion automatique
  username?: string; // Username optionnel pour la connexion automatique
  user?: {
    username: string;
    email: string;
  };
}
@Injectable({ providedIn: 'root' })
export class AuthService {
  private apiUrl = 'http://127.0.0.1:5000/api/auth';
  private loggedInSubject = new BehaviorSubject<boolean>(this.hasToken());

  constructor(private http: HttpClient, private router: Router) {} // <-- inject Router

  private hasToken(): boolean {
    if (typeof window === 'undefined') return false; // safe for SSR
    return !!localStorage.getItem('token');
  }

  get isLoggedIn$(): Observable<boolean> {
    return this.loggedInSubject.asObservable();
  }

  login(username: string, password: string) {
    return this.http.post<LoginResponse>(`${this.apiUrl}/login`, { username, password }, {
      headers: new HttpHeaders({ 'Content-Type': 'application/json' })
    }).pipe(
      tap(res => {
        localStorage.setItem('token', res.token);
        localStorage.setItem('username', res.username);
        this.loggedInSubject.next(true);
      })
    );
  }

  logout(): void {
    if (typeof window !== 'undefined') {
      localStorage.removeItem('token');
      localStorage.removeItem('username');
    }
    this.loggedInSubject.next(false); // Notify subscribers
    this.router.navigate(['/login']); // <-- redirect to login page
  }

  register(username: string, email: string, password: string): Observable<RegisterResponse> {
    return this.http.post<RegisterResponse>(
      `${this.apiUrl}/register`,
      { username, email, password },
      { headers: new HttpHeaders({ 'Content-Type': 'application/json' }) }
    );
  }
}
