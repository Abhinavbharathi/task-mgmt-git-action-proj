Import { Component, OnInit, inject, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';

interface Task {
  id: number;
  title: string;
  completed: boolean;
}

@Component({
  selector: 'app-root',
  standalone: true,
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App implements OnInit {
  private http = inject(HttpClient);
  private apiUrl = 'https://YOUR-BACKEND-PROJECT.vercel.app/tasks';

  tasks = signal<Task[]>([]);

  ngOnInit(): void {
    this.loadTasks();
  }

  loadTasks(): void {
    this.http.get<Task[]>(this.apiUrl).subscribe({
      next: (data) => this.tasks.set(data),
      error: (err) => console.error('Failed to load tasks:', err)
    });
  }

  addTask(event: Event, title: string): void {
    event.preventDefault();
    const taskTitle = title.trim();
    if (!taskTitle) return;

    this.http.post<Task>(this.apiUrl, { title: taskTitle, completed: false }).subscribe({
      next: (createdTask) => this.tasks.update(tasks => [...tasks, createdTask]),
      error: (err) => console.error('Failed to add task:', err)
    });
  }

  toggleTask(id: number): void {
    const target = this.tasks().find(t => t.id === id);
    if (!target) return;

    this.http.put<Task>(`${this.apiUrl}/${id}`, {
      ...target,
      completed: !target.completed
    }).subscribe({
      next: (updated) => {
        this.tasks.update(tasks =>
          tasks.map(task => (task.id === id ? updated : task))
        );
      },
      error: (err) => console.error('Failed to toggle task:', err)
    });
  }

  deleteTask(id: number): void {
    this.http.delete(`${this.apiUrl}/${id}`).subscribe({
      next: () => {
        this.tasks.update(tasks => tasks.filter(task => task.id !== id));
      },
      error: (err) => console.error('Failed to delete task:', err)
    });
  }

  get completedCount(): number {
    return this.tasks().filter(task => task.completed).length;
  }

  get pendingCount(): number {
    return this.tasks().filter(task => !task.completed).length;
  }
}
 Where should I paste it
