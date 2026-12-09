from dataclasses import field
import math

import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK


@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.reset()
        self.history = []

        self.width = 350
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20

        self.result = ft.Text(
            value="0",
            color=ft.Colors.WHITE,
            size=28,
        )

        # 追加機能④：計算履歴
        self.history_text = ft.Text(
            value="まだ履歴はありません",
            color=ft.Colors.WHITE_70,
            size=14,
        )

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[self.result],
                    alignment=ft.MainAxisAlignment.END,
                ),

                # 追加した機能のボタン
                self.make_row(["⌫", "x²", "√", "1/x"]),

                self.make_row(["AC", "+/-", "%", "/"]),
                self.make_row(["7", "8", "9", "*"]),
                self.make_row(["4", "5", "6", "-"]),
                self.make_row(["1", "2", "3", "+"]),
                self.make_row(["0", ".", "="]),

                ft.Text(
                    value="計算履歴（最新5件）",
                    color=ft.Colors.WHITE,
                    size=16,
                ),
                self.history_text,
            ]
        )

    def make_row(self, labels):
        """ボタンを横一列に並べる。"""
        buttons = []

        for label in labels:
            if label in ("+", "-", "*", "/", "="):
                button_class = ActionButton
            elif label in ("AC", "+/-", "%", "⌫", "x²", "√", "1/x"):
                button_class = ExtraActionButton
            else:
                button_class = DigitButton

            buttons.append(
                button_class(
                    content=label,
                    expand=2 if label == "0" else 1,
                    on_click=self.button_clicked,
                )
            )

        return ft.Row(controls=buttons)

    def button_clicked(self, e):
        data = e.control.content

        if data == "AC":
            self.result.value = "0"
            self.reset()
            self.update()
            return

        # エラーの後は数字・小数点で入力し直せる
        if self.result.value == "Error":
            if data not in "0123456789.":
                return
            self.result.value = "0"
            self.reset()

        try:
            if data in "0123456789.":
                self.input_digit(data)

            # 追加機能①：1文字削除
            elif data == "⌫":
                if not self.new_operand:
                    text = self.result.value[:-1]
                    self.result.value = (
                        "0" if text in ("", "-") else text
                    )

            elif data in ("+", "-", "*", "/"):
                # 途中の計算を先に行う
                if self.operator is not None and not self.new_operand:
                    self.finish_calculation()

                self.operand1 = float(self.result.value)
                self.operator = data
                self.new_operand = True

            elif data == "=":
                if self.operator is not None:
                    self.finish_calculation()
                self.reset()

            # 追加機能②・③・⑤
            elif data in ("x²", "√", "1/x"):
                value = float(self.result.value)
                before = self.format_number(value)

                if data == "x²":
                    answer = value ** 2
                    expression = f"({before})²"

                elif data == "√":
                    # 負の数はValueErrorになり、Errorを表示する
                    answer = math.sqrt(value)
                    expression = f"√({before})"

                else:
                    # 0はZeroDivisionErrorになり、Errorを表示する
                    answer = 1 / value
                    expression = f"1 / ({before})"

                self.result.value = self.format_number(answer)
                self.add_history(
                    f"{expression} = {self.result.value}"
                )
                self.new_operand = True

            elif data == "%":
                value = float(self.result.value)
                self.result.value = self.format_number(value / 100)
                self.new_operand = True

            elif data == "+/-":
                value = float(self.result.value)
                self.result.value = self.format_number(-value)

        except (ValueError, ZeroDivisionError, OverflowError):
            self.result.value = "Error"
            self.reset()

        self.update()

    def input_digit(self, data):
        """数字と小数点を入力する。"""
        if self.new_operand:
            self.result.value = "0"
            self.new_operand = False

        if data == ".":
            # 小数点は1つだけ入力できる
            if "." not in self.result.value:
                self.result.value += "."

        elif self.result.value == "0":
            self.result.value = data

        else:
            self.result.value += data

    def finish_calculation(self):
        """四則演算を実行して履歴に追加する。"""
        operand2 = float(self.result.value)
        answer = self.calculate(
            self.operand1,
            operand2,
            self.operator,
        )

        self.result.value = self.format_number(answer)

        self.add_history(
            f"{self.format_number(self.operand1)} "
            f"{self.operator} "
            f"{self.format_number(operand2)} "
            f"= {self.result.value}"
        )

    def add_history(self, text):
        """最新5件の計算履歴を表示する。"""
        self.history.append(text)
        self.history = self.history[-5:]
        self.history_text.value = "\n".join(self.history)

    def format_number(self, num):
        """表示用の文字列に変換する。"""
        if not math.isfinite(num):
            raise ValueError("表示できない数値です")

        if num == 0:
            return "0"

        if num.is_integer():
            return str(int(num))

        return format(num, ".15g")

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return operand1 + operand2
        elif operator == "-":
            return operand1 - operand2
        elif operator == "*":
            return operand1 * operand2
        elif operator == "/":
            return operand1 / operand2

        raise ValueError("不明な演算子です")

    def reset(self):
        self.operator = None
        self.operand1 = 0.0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"
    page.scroll = ft.ScrollMode.AUTO
    page.add(CalculatorApp())


if __name__ == "__main__":
    ft.run(main)