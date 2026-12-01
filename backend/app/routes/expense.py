"""
Expense routes - Expense management, invoice upload, and AI analysis
"""
from flask import Blueprint, request, jsonify, current_app
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename
import os
import openai
from sqlalchemy import func

from config.database import db
from app.models.expense import Expense
from app.models.anomaly import Anomaly
from app.utils.decorators import manager_required
from app.utils.helpers import paginate_query, allowed_file, save_uploaded_file

# Create blueprint
bp = Blueprint('expenses', __name__, url_prefix='/api/v1/expenses')


@bp.route('', methods=['POST'])
@manager_required
def create_expense(current_user):
    """
    POST /api/v1/expenses
    Create a new expense with optional invoice upload (manager only)

    Request body (multipart/form-data):
    {
        "expense_type": "electricity",
        "amount": 1500.50,
        "expense_date": "2024-01-15",
        "description": "January electricity bill",
        "invoice": <file>  // optional
    }
    """
    try:
        # Validate required fields
        expense_type = request.form.get('expense_type')
        amount = request.form.get('amount')
        expense_date = request.form.get('expense_date')
        description = request.form.get('description', '').strip()

        if not expense_type or not amount or not expense_date:
            return jsonify({
                'success': False,
                'error': 'expense_type, amount, and expense_date are required'
            }), 400

        # Validate expense type
        valid_types = ['electricity', 'water', 'gas', 'cleaning', 'maintenance',
                       'security', 'elevator', 'insurance', 'other']
        if expense_type not in valid_types:
            return jsonify({
                'success': False,
                'error': f'expense_type must be one of: {", ".join(valid_types)}'
            }), 400

        # Validate amount
        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError
        except (ValueError, TypeError):
            return jsonify({
                'success': False,
                'error': 'Amount must be a positive number'
            }), 400

        # Validate date format
        try:
            expense_date_obj = datetime.strptime(expense_date, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'expense_date must be in YYYY-MM-DD format'
            }), 400

        # Handle file upload
        invoice_path = None
        if 'invoice' in request.files:
            file = request.files['invoice']
            if file and file.filename and allowed_file(file.filename):
                invoice_path = save_uploaded_file(file, 'invoices')
            elif file and file.filename:
                return jsonify({
                    'success': False,
                    'error': 'Invalid file type. Allowed types: pdf, png, jpg, jpeg'
                }), 400

        # Create expense
        new_expense = Expense(
            expense_type=expense_type,
            amount=amount,
            expense_date=expense_date_obj,
            description=description,
            invoice_path=invoice_path,
            created_by=current_user.id,
            ai_analyzed=False
        )

        db.session.add(new_expense)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': new_expense.to_dict(),
            'message': 'Expense created successfully'
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('', methods=['GET'])
@manager_required
def list_expenses(current_user):
    """
    GET /api/v1/expenses
    List all expenses with pagination (manager only)

    Query params:
    - page: Page number (default: 1)
    - limit: Items per page (default: 20)
    - expense_type: Filter by type
    - start_date: Filter by start date (YYYY-MM-DD)
    - end_date: Filter by end date (YYYY-MM-DD)
    - ai_analyzed: Filter by AI analysis status (true/false)
    """
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        expense_type = request.args.get('expense_type')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        ai_analyzed = request.args.get('ai_analyzed')

        # Build query
        query = Expense.query

        # Apply filters
        if expense_type:
            query = query.filter_by(expense_type=expense_type)

        if start_date:
            try:
                start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
                query = query.filter(Expense.expense_date >= start_date_obj)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': 'start_date must be in YYYY-MM-DD format'
                }), 400

        if end_date:
            try:
                end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
                query = query.filter(Expense.expense_date <= end_date_obj)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': 'end_date must be in YYYY-MM-DD format'
                }), 400

        if ai_analyzed is not None:
            ai_analyzed_bool = ai_analyzed.lower() == 'true'
            query = query.filter_by(ai_analyzed=ai_analyzed_bool)

        # Order by expense date (newest first)
        query = query.order_by(Expense.expense_date.desc())

        # Paginate
        result = paginate_query(query, page, limit)

        # Convert to dict
        expenses = [expense.to_dict() for expense in result['items']]

        return jsonify({
            'success': True,
            'data': {
                'expenses': expenses,
                'pagination': result['pagination']
            }
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/<int:expense_id>/analyze', methods=['POST'])
@manager_required
def analyze_expense(current_user, expense_id):
    """
    POST /api/v1/expenses/:id/analyze
    Analyze expense invoice using OpenAI (manager only)

    This endpoint:
    1. Reads the invoice file
    2. Sends it to OpenAI for analysis
    3. Extracts category, confidence, and anomalies
    4. Creates anomaly records if significant changes detected
    """
    try:
        expense = Expense.query.get(expense_id)

        if not expense:
            return jsonify({
                'success': False,
                'error': 'Expense not found'
            }), 404

        if not expense.invoice_path:
            return jsonify({
                'success': False,
                'error': 'No invoice file attached to this expense'
            }), 400

        if expense.ai_analyzed:
            return jsonify({
                'success': False,
                'error': 'Expense already analyzed'
            }), 400

        # Get invoice file path
        invoice_full_path = os.path.join(
            current_app.config['UPLOAD_FOLDER'],
            expense.invoice_path
        )

        if not os.path.exists(invoice_full_path):
            return jsonify({
                'success': False,
                'error': 'Invoice file not found'
            }), 404

        # Initialize OpenAI client
        openai.api_key = current_app.config['OPENAI_API_KEY']

        # Read file and prepare for OpenAI
        with open(invoice_full_path, 'rb') as file:
            # For image files, use vision API
            if invoice_full_path.lower().endswith(('.png', '.jpg', '.jpeg')):
                import base64
                file_content = base64.b64encode(file.read()).decode('utf-8')
                file_type = 'image'
            else:
                # For PDF files, we'd need OCR - simplified here
                file_content = "PDF invoice"
                file_type = 'pdf'

        # Prepare prompt for OpenAI
        prompt = f"""Analyze this invoice/expense document for an apartment building management system.

Expense Details:
- Type: {expense.expense_type}
- Amount: {expense.amount} TL
- Date: {expense.expense_date}
- Description: {expense.description}

Please analyze and provide:
1. Category confirmation or correction (electricity, water, gas, cleaning, maintenance, security, elevator, insurance, other)
2. Confidence score (0-100) in your categorization
3. Any notable details from the invoice

Respond ONLY in this JSON format:
{{
    "category": "expense_type",
    "confidence": 95,
    "notes": "Brief analysis notes"
}}"""

        # Call OpenAI API
        try:
            if file_type == 'image':
                response = openai.ChatCompletion.create(
                    model="gpt-4o",
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": prompt},
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/jpeg;base64,{file_content}"
                                    }
                                }
                            ]
                        }
                    ],
                    max_tokens=500
                )
            else:
                response = openai.ChatCompletion.create(
                    model="gpt-4o",
                    messages=[
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=500
                )

            ai_response = response.choices[0].message.content.strip()

            # Parse JSON response
            import json
            try:
                ai_data = json.loads(ai_response)
            except json.JSONDecodeError:
                # Try to extract JSON from markdown code block
                if "```json" in ai_response:
                    ai_response = ai_response.split("```json")[1].split("```")[0].strip()
                    ai_data = json.loads(ai_response)
                else:
                    raise

            # Update expense with AI analysis
            expense.ai_analyzed = True
            expense.ai_category = ai_data.get('category', expense.expense_type)
            expense.ai_confidence = ai_data.get('confidence', 0)
            expense.ai_notes = ai_data.get('notes', '')

            # Check for anomalies by comparing with previous months
            # Get average of last 3 months for same expense type
            three_months_ago = expense.expense_date - timedelta(days=90)
            previous_expenses = db.session.query(func.avg(Expense.amount)).filter(
                Expense.expense_type == expense.expense_type,
                Expense.expense_date >= three_months_ago,
                Expense.expense_date < expense.expense_date,
                Expense.id != expense.id
            ).scalar()

            if previous_expenses:
                previous_avg = float(previous_expenses)
                current_amount = float(expense.amount)
                percentage_change = ((current_amount - previous_avg) / previous_avg) * 100

                # Create anomaly if change is significant (>30% or <-30%)
                if abs(percentage_change) > 30:
                    anomaly_type = 'spike' if percentage_change > 0 else 'drop'
                    severity = 'critical' if abs(percentage_change) > 50 else 'high' if abs(percentage_change) > 40 else 'medium'

                    new_anomaly = Anomaly(
                        expense_id=expense.id,
                        anomaly_type=anomaly_type,
                        severity=severity,
                        description=f"{expense.expense_type.capitalize()} shows {abs(percentage_change):.1f}% {anomaly_type} compared to 3-month average",
                        percentage_change=percentage_change,
                        expected_value=previous_avg,
                        actual_value=current_amount,
                        is_acknowledged=False
                    )
                    db.session.add(new_anomaly)

            db.session.commit()

            return jsonify({
                'success': True,
                'data': {
                    'expense': expense.to_dict(),
                    'ai_analysis': {
                        'category': expense.ai_category,
                        'confidence': float(expense.ai_confidence) if expense.ai_confidence else 0,
                        'notes': expense.ai_notes
                    }
                },
                'message': 'Invoice analyzed successfully'
            }), 200

        except openai.error.OpenAIError as oe:
            return jsonify({
                'success': False,
                'error': f'OpenAI API error: {str(oe)}'
            }), 500

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/anomalies', methods=['GET'])
@manager_required
def list_anomalies(current_user):
    """
    GET /api/v1/expenses/anomalies
    List all detected anomalies (manager only)

    Query params:
    - page: Page number (default: 1)
    - limit: Items per page (default: 20)
    - severity: Filter by severity (low, medium, high, critical)
    - is_acknowledged: Filter by acknowledgment status (true/false)
    """
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        severity = request.args.get('severity')
        is_acknowledged = request.args.get('is_acknowledged')

        # Build query
        query = Anomaly.query

        # Apply filters
        if severity:
            query = query.filter_by(severity=severity)

        if is_acknowledged is not None:
            is_ack_bool = is_acknowledged.lower() == 'true'
            query = query.filter_by(is_acknowledged=is_ack_bool)

        # Order by detected date (newest first)
        query = query.order_by(Anomaly.detected_at.desc())

        # Paginate
        result = paginate_query(query, page, limit)

        # Convert to dict
        anomalies = [anomaly.to_dict() for anomaly in result['items']]

        return jsonify({
            'success': True,
            'data': {
                'anomalies': anomalies,
                'pagination': result['pagination']
            }
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/anomalies/<int:anomaly_id>', methods=['PUT'])
@manager_required
def acknowledge_anomaly(current_user, anomaly_id):
    """
    PUT /api/v1/expenses/anomalies/:id
    Acknowledge an anomaly (manager only)

    Request body:
    {
        "is_acknowledged": true,
        "manager_notes": "Checked with electricity company, price increase is normal"
    }
    """
    try:
        anomaly = Anomaly.query.get(anomaly_id)

        if not anomaly:
            return jsonify({
                'success': False,
                'error': 'Anomaly not found'
            }), 404

        data = request.get_json()

        # Update acknowledgment
        if 'is_acknowledged' in data:
            anomaly.is_acknowledged = data['is_acknowledged']
            if anomaly.is_acknowledged:
                anomaly.acknowledged_at = datetime.utcnow()
                anomaly.acknowledged_by = current_user.id

        if 'manager_notes' in data:
            anomaly.manager_notes = data['manager_notes'].strip()

        db.session.commit()

        return jsonify({
            'success': True,
            'data': anomaly.to_dict(),
            'message': 'Anomaly updated successfully'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
