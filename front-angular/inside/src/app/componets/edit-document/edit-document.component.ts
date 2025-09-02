import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, FormGroup, Validators, FormArray, AbstractControl, ReactiveFormsModule } from '@angular/forms';
import { Router, ActivatedRoute, RouterModule } from '@angular/router';
import { DocumentService, DocumentModel, StateModel } from '../../services/document.service';

@Component({
  selector: 'app-edit-document',
  imports: [CommonModule, ReactiveFormsModule, RouterModule],
  templateUrl: './edit-document.component.html',
  styleUrl: './edit-document.component.css'
})
export class EditDocumentComponent implements OnInit {

  documentForm: FormGroup;
  isSubmitting = false;
  errorMessage = '';
  documentId!: number;

  etats: string[] = ['REP', 'HS', 'SWA', 'BRK'];
  brkSubTypes: string[] = ['KC', 'ILL'];

  constructor(
    private fb: FormBuilder,
    private documentService: DocumentService,
    private router: Router,
    private route: ActivatedRoute
  ) {
    this.documentForm = this.fb.group({
      numero_dossier: ['', [Validators.required, Validators.minLength(2)]],
      numero_carton: ['', [Validators.required, Validators.minLength(2)]],
      modele: ['', [Validators.required, Validators.minLength(2)]],
      states: this.fb.array([])
    });
  }

  ngOnInit(): void {
    // Get document ID from route
    this.documentId = Number(this.route.snapshot.paramMap.get('id'));
    if (this.documentId) {
      this.loadDocument(this.documentId);
    }
  }

  get states(): FormArray {
    return this.documentForm.get('states') as FormArray;
  }

  addState(name: string = '', quantity: number = 1, brkSubtype: string = ''): void {
    const stateGroup = this.fb.group({
      name: [name, Validators.required],
      quantity: [quantity, [Validators.required, Validators.min(1)]],
      brkSubtype: [brkSubtype]
    });
    this.states.push(stateGroup);
  }

  removeState(index: number): void {
    this.states.removeAt(index);
  }

  isFieldInvalid(field: string, group?: AbstractControl): boolean {
    const control = group ? (group as FormGroup).get(field) : this.documentForm.get(field);
    return !!(control && control.invalid && (control.dirty || control.touched));
  }

  getErrorMessage(field: string, group?: AbstractControl): string {
    const control = group ? (group as FormGroup).get(field) : this.documentForm.get(field);
    if (!control || !control.errors) return '';
    if (control.errors['required']) return 'Ce champ est requis';
    if (control.errors['minlength']) return `Minimum ${control.errors['minlength'].requiredLength} caractères`;
    if (control.errors['min']) return `La valeur minimale est ${control.errors['min'].min}`;
    return 'Champ invalide';
  }

  loadDocument(id: number): void {
    this.documentService.getDocumentById(id).subscribe({
      next: (doc: DocumentModel) => {
        this.documentForm.patchValue({
          numero_dossier: doc.numero_dossier,
          numero_carton: doc.numero_carton,
          modele: doc.modele
        });

        // Clear existing states
        while (this.states.length) {
          this.states.removeAt(0);
        }

        // Populate states
        doc.states?.forEach(s => {
          const [name, brkSubtype] = s.name.startsWith('BRK-') ? ['BRK', s.name.split('-')[1]] : [s.name, ''];
          this.addState(name, s.quantity, brkSubtype);
        });
      },
      error: () => {
        this.errorMessage = 'Document introuvable';
      }
    });
  }

  updateDocument(): void {
    if (this.isSubmitting || this.documentForm.invalid) return;

    this.isSubmitting = true;
    this.errorMessage = '';

    const states: StateModel[] = this.states.value.map((s: any) => {
      if (s.name === 'BRK' && s.brkSubtype) {
        return { name: `BRK-${s.brkSubtype}`, quantity: s.quantity };
      }
      return { name: s.name, quantity: s.quantity };
    });

    const updatedDocument: DocumentModel = {
      id: this.documentId,
      numero_dossier: this.documentForm.get('numero_dossier')?.value,
      numero_carton: this.documentForm.get('numero_carton')?.value,
      modele: this.documentForm.get('modele')?.value,
      states: states
    };

    this.documentService.updateDocument(this.documentId, updatedDocument).subscribe({
      next: () => this.router.navigate(['/dashboard']),
      error: (err) => {
        this.errorMessage = err.error?.message || 'Erreur lors de la mise à jour du document.';
        this.isSubmitting = false;
      }
    });
  }

  onSubmit(): void {
    if (this.documentForm.valid) {
      this.updateDocument();
    } else {
      this.markFormGroupTouched();
    }
  }

  markFormGroupTouched(): void {
    Object.keys(this.documentForm.controls).forEach(key => {
      const control = this.documentForm.get(key);
      control?.markAsTouched();
    });
    this.states.controls.forEach(ctrl => ctrl.markAllAsTouched());
  }

}
