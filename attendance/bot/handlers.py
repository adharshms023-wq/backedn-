from telegram import Update
from telegram.ext import ContextTypes
from datetime import date
from asgiref.sync import sync_to_async

from attendance.models import Employee, Attendance, LeaveBalance


async def attendance_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        await query.answer()

        telegram_id = str(query.from_user.id)
        employee_name = query.from_user.first_name or "Unknown"

        today = date.today()
        action = query.data.lower()

        # Get or create employee
        employee, _ = await sync_to_async(
            Employee.objects.get_or_create
        )(
            telegram_id=telegram_id,
            defaults={
                "name": employee_name
            }
        )

        # Check existing attendance for today
        attendance = await sync_to_async(
            Attendance.objects.filter(
                employee=employee,
                date=today
            ).first
        )()

        # ======================
        # PRESENT
        # ======================
        if action == "present":

            if attendance:
                attendance.status = "PRESENT"
                await sync_to_async(attendance.save)()
            else:
                await sync_to_async(Attendance.objects.create)(
                    employee=employee,
                    date=today,
                    status="PRESENT"
                )

            await query.edit_message_text(
                "✅ Attendance marked as PRESENT"
            )
            return

        # ======================
        # LEAVE
        # ======================
        if action == "leave":

            leave_balance, _ = await sync_to_async(
                LeaveBalance.objects.get_or_create
            )(
                employee=employee,
                year=today.year,
                month=today.month,
                defaults={
                    "total_leaves": 4,
                    "used_leaves": 0
                }
            )

            remaining = (
                leave_balance.total_leaves
                - leave_balance.used_leaves
            )

            # Already marked leave today
            if attendance and attendance.status == "LEAVE":

                await query.edit_message_text(
                    f"🌴 Leave already marked today\nRemaining leaves: {remaining}"
                )
                return

            # No leave balance left
            if remaining <= 0:

                if attendance:
                    attendance.status = "ABSENT"
                    await sync_to_async(attendance.save)()
                else:
                    await sync_to_async(Attendance.objects.create)(
                        employee=employee,
                        date=today,
                        status="ABSENT"
                    )

                await query.edit_message_text(
                    "⚠️ No leave balance remaining.\nMarked as ABSENT."
                )
                return

            # Deduct one leave
            leave_balance.used_leaves += 1
            await sync_to_async(leave_balance.save)()

            remaining = (
                leave_balance.total_leaves
                - leave_balance.used_leaves
            )

            if attendance:
                attendance.status = "LEAVE"
                await sync_to_async(attendance.save)()
            else:
                await sync_to_async(Attendance.objects.create)(
                    employee=employee,
                    date=today,
                    status="LEAVE"
                )

            await query.edit_message_text(
                f"🌴 Leave approved\nRemaining leaves: {remaining}"
            )
            return

        # Unknown button
        await query.edit_message_text(
            "⚠️ Unknown action."
        )

    except Exception as e:
        import traceback

        print("\n❌ CALLBACK ERROR")
        print(e)
        traceback.print_exc()

        try:
            await query.edit_message_text(
                f"❌ Error: {str(e)}"
            )
        except Exception:
            pass