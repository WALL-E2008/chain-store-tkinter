import tkinter as tk  
from tkinter import messagebox 
from tkinter import filedialog
from tkinter import colorchooser
import datetime

# from tkinter import *

#___Data_______________________________

branches = {
    "شعبه مرکزی": {
        "address": "تهران، خیابان ولیعصر",     
        "products": {                         
            "برنج ۱۰ کیلویی": {"price": 950000, "qty": 25},   
            "روغن ۱.۸ لیتری": {"price": 320000, "qty": 40},
            "شکر ۱ کیلویی": {"price": 65000, "qty": 60},
            "چای ۴۵۰ گرمی": {"price": 280000, "qty": 30},
            "ماکارونی ۷۰۰ گرمی": {"price": 45000, "qty": 80},
        },
    },
    "شعبه کرج": {
        "address": "کرج، میدان طالقانی",        
        "products": {                         
            "برنج ۱۰ کیلویی": {"price": 930000, "qty": 15},
            "شکر ۱ کیلویی": {"price": 63000, "qty": 45},
            "رب گوجه ۸۰۰ گرمی": {"price": 92000, "qty": 20},
            "پنیر پیتزا ۴۰۰ گرمی": {"price": 178000, "qty": 18},
        },
    },
    "شعبه اصفهان": {
        "address": "اصفهان، چهارباغ بالا",       
        "products": {                        
            "چای ۴۵۰ گرمی": {"price": 275000, "qty": 25},
            "بیسکویت ساقه طلایی": {"price": 37000, "qty": 60},
            "نوشابه خانواده": {"price": 53000, "qty": 75},
            "دستمال کاغذی": {"price": 68000, "qty": 40},
        },
    },
}

bank_bin_dict = {
    "6037": "بانک ملی ایران",
    "6104": "بانک ملت",
    "6273": "بانک تجارت",
    "6391": "بانک سامان",
    "6393": "بانک پاسارگاد",
    "5048": "بانک شهر",
}

admin_password = "123"  
tax_percent = 9    #مالیات ارزش افزوده

current_branch_name = "شعبه مرکزی"
shopping_cart = {}   
last_receipt_text = ""  
visible_product_names = []

#___root________________________________________________________________________________________________

root = tk.Tk()  
root.title("فروشگاه")
root.geometry("1000x650")  
current_bg_color = "#f0f0f0" 
root.configure(bg=current_bg_color)   

#___functions_____________________________________________________________________________________________

def get_current_products():
     return branches[current_branch_name]["products"]

def format_price(number):
     return f"{number:,.0f}"


#___Products________________

def refresh_product_list():
     
    product_listbox.delete(0, tk.END) 
    search_text = search_entry.get().strip()

    global visible_product_names  
    visible_product_names = []

    products = get_current_products() 

    for product_name in products:              
        info = products[product_name]           

        if search_text != "" and search_text not in product_name:
            continue                           

      
        line_text = product_name + "   |   قیمت: " + format_price(info["price"]) + \
                    " تومان   |   موجودی: " + str(info["qty"])

        product_listbox.insert(tk.END, line_text)  
        visible_product_names.append(product_name)

        if info["qty"] <= 0:
            product_listbox.itemconfig(tk.END, fg="red")


def on_product_selected(event):

    selected_index = product_listbox.curselection()  
    if not selected_index:
        return                                       

    index_number = selected_index[0]                   
    product_name = visible_product_names[index_number]   
    info = get_current_products()[product_name]        

    detail_text = "نام محصول: " + product_name + "\n" + \
                  "قیمت واحد: " + format_price(info["price"]) + " تومان\n" + \
                  "موجودی فعلی: " + str(info["qty"]) + " عدد"

    product_detail_message.config(text=detail_text)


#___branches________________

def change_branch(new_branch_name):
 
    global current_branch_name           
    current_branch_name = new_branch_name   

    branch_name_label.config(text=current_branch_name)  

    address_text = "آدرس: " + branches[current_branch_name]["address"]
    address_label.config(text=address_text)             

    shopping_cart.clear()       
    refresh_product_list()      
    refresh_cart_view()      

    status_label.config(text="شعبه به «" + current_branch_name + "» تغییر یافت.")

#___Shopping_________________

def add_to_cart():

    selected_index = product_listbox.curselection()  
    if not selected_index:
        messagebox.showwarning("هشدار", "لطفاً ابتدا یک محصول از لیست انتخاب کنید.")
        return                                         

    index_number = selected_index[0]
    product_name = visible_product_names[index_number]  
    info = get_current_products()[product_name]         

    try:
        wanted_qty = int(qty_spinbox.get())  
    except ValueError:
        messagebox.showerror("خطا", "تعداد وارد شده یک عدد معتبر نیست.")
        return

    if wanted_qty <= 0:
        messagebox.showerror("خطا", "تعداد باید بزرگ‌تر از صفر باشد.")
        return

    already_in_cart = shopping_cart.get(product_name, 0)  

    if already_in_cart + wanted_qty > info["qty"]:
    
        messagebox.showerror(
            "موجودی ناکافی",
            "موجودی این محصول در شعبه کافی نیست.\nموجودی قابل فروش: " + str(info["qty"]) + " عدد"
        )
        return

    shopping_cart[product_name] = already_in_cart + wanted_qty 
    status_label.config(text="«" + product_name + "» به سبد خرید افزوده شد.")
    refresh_cart_view()   


def clear_cart():

    if len(shopping_cart) == 0:
        return  

    answer = messagebox.askyesno("پاک کردن سبد", "آیا سبد خرید کاملاً پاک شود؟")
    if answer:                     
        shopping_cart.clear()      
        refresh_cart_view()       


def calculate_totals():
  
    products = get_current_products()
    subtotal = 0  

    for product_name in shopping_cart:   
        qty = shopping_cart[product_name]      
        price = products[product_name]["price"] 
        subtotal = subtotal + (price * qty)       

    if member_checkbox_var.get():
        member_discount = subtotal * 0.05
    else:
        member_discount = 0

    manual_discount_percent = discount_scale.get()     
    manual_discount = subtotal * (manual_discount_percent / 100)

    after_discount = subtotal - member_discount - manual_discount
    if after_discount < 0:
        after_discount = 0  

    tax_amount = after_discount * (tax_percent / 100)   

    final_total = after_discount + tax_amount   

    return {
        "subtotal": subtotal,
        "member_discount": member_discount,
        "manual_discount": manual_discount,
        "manual_discount_percent": manual_discount_percent,
        "tax_amount": tax_amount,
        "final_total": final_total,
    }


def refresh_cart_view():
    

    products = get_current_products()

    cart_textbox.config(state=tk.NORMAL)     
    cart_textbox.delete("1.0", tk.END)       
    if len(shopping_cart) == 0:
        cart_textbox.insert(tk.END, "سبد خرید خالی است.\n")
    else:
        for product_name in shopping_cart:                 
            qty = shopping_cart[product_name]
            price = products[product_name]["price"]
            line_total = price * qty
            line = product_name + "  x" + str(qty) + "  =  " + format_price(line_total) + " تومان\n"
            cart_textbox.insert(tk.END, line)  

    totals = calculate_totals()   

    cart_textbox.insert(tk.END, "\n------------------------------\n")
    cart_textbox.insert(tk.END, "جمع جزء: " + format_price(totals["subtotal"]) + " تومان\n")

    if totals["member_discount"] > 0:
        cart_textbox.insert(tk.END, "تخفیف عضویت: -" + format_price(totals["member_discount"]) + " تومان\n")

    if totals["manual_discount"] > 0:
        cart_textbox.insert(
            tk.END,
            "تخفیف ویژه (" + str(totals["manual_discount_percent"]) + "٪): -" +
            format_price(totals["manual_discount"]) + " تومان\n"
        )

    cart_textbox.insert(tk.END, "مالیات (" + str(tax_percent) + "٪): +" + format_price(totals["tax_amount"]) + " تومان\n")
    cart_textbox.insert(tk.END, "------------------------------\n")
    cart_textbox.insert(tk.END, "مبلغ نهایی: " + format_price(totals["final_total"]) + " تومان\n")

    cart_textbox.config(state=tk.DISABLED)   

    total_label.config(text="جمع کل: " + format_price(totals["final_total"]) + " تومان")

#___Bank_________________

def detect_bank_from_card(event):

    raw_text = card_entry.get()                      
    digits_only = ""                                

    for ch in raw_text:         
        if ch.isdigit():         
            digits_only = digits_only + ch  
    if len(digits_only) < 4:
        bank_name_label.config(text="بانک: ---")  
        return

    bin_code = digits_only[0:4]       
    bank_name = bank_bin_dict.get(bin_code)   

    if bank_name:
        bank_name_label.config(text="بانک: " + bank_name) 
    else:
        bank_name_label.config(text="بانک: شناسایی نشد")    


def on_payment_method_changed():
  
    if payment_method_var.get() == "card":
        card_frame.pack(fill=tk.X, pady=5)   
    else:
        card_frame.pack_forget() 

#___Receipt_________________

def build_receipt_text():

    products = get_current_products()
    totals = calculate_totals()
    now_text = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")   #strftime => string format time

    lines = []   
    lines.append("=" * 40)
    lines.append("فروشگاه زنجیره‌ای - رسید خرید")
    lines.append("=" * 40)
    lines.append("شعبه: " + current_branch_name)
    lines.append("آدرس: " + branches[current_branch_name]["address"])
    lines.append("تاریخ و ساعت: " + now_text)
    lines.append("-" * 40)

    for product_name in shopping_cart:              
        qty = shopping_cart[product_name]
        price = products[product_name]["price"]
        line_total = price * qty
        lines.append(product_name + "  x" + str(qty) + "  =  " + format_price(line_total) + " تومان")

    lines.append("-" * 40)
    lines.append("جمع جزء: " + format_price(totals["subtotal"]) + " تومان")

    if totals["member_discount"] > 0:
        lines.append("تخفیف عضویت: -" + format_price(totals["member_discount"]) + " تومان")

    if totals["manual_discount"] > 0:
        lines.append("تخفیف ویژه: -" + format_price(totals["manual_discount"]) + " تومان")

    lines.append("مالیات: +" + format_price(totals["tax_amount"]) + " تومان")
    lines.append("=" * 40)
    lines.append("مبلغ نهایی: " + format_price(totals["final_total"]) + " تومان")
    lines.append("=" * 40)

    if payment_method_var.get() == "cash":
        lines.append("روش پرداخت: نقدی")
    else:
        lines.append("روش پرداخت: کارت بانکی")
        lines.append("شماره کارت: " + card_entry.get())
        lines.append("بانک: " + bank_name_label.cget("text").replace("بانک: ", ""))

    lines.append("از خرید شما متشکریم!")

    return "\n".join(lines)  


def finalize_purchase():

    if len(shopping_cart) == 0:
        messagebox.showwarning("سبد خالی", "سبد خرید شما خالی است.")
        return

    answer = messagebox.askyesno("تایید نهایی", "آیا از ثبت نهایی خرید مطمئن هستید؟")
    if not answer:
        return   

    products = get_current_products()
    for product_name in shopping_cart:        
        qty = shopping_cart[product_name]
        products[product_name]["qty"] = products[product_name]["qty"] - qty

    global last_receipt_text
    last_receipt_text = build_receipt_text()   

    save_receipt_to_file()  

    shopping_cart.clear()           
    refresh_product_list()          
    refresh_cart_view()            
    card_entry.delete(0, tk.END)       
    bank_name_label.config(text="بانک: ---")
    status_label.config(text="خرید با موفقیت ثبت شد.")


def save_receipt_to_file():
    
    if last_receipt_text == "":
        messagebox.showinfo("توجه", "هنوز رسیدی برای ذخیره وجود ندارد.")
        return

    file_path = filedialog.asksaveasfilename(
        title="ذخیره رسید خرید",                      
        defaultextension=".txt",                     
        initialfile="receipt.txt",                    
        filetypes=[("فایل متنی", "*.txt")]               
    )

    if not file_path:
        return   

    
    file = open(file_path, "w", encoding="utf-8")
    file.write(last_receipt_text)  
    file.close()                  

    messagebox.showinfo("ذخیره موفق", "رسید با موفقیت در فایل زیر ذخیره شد:\n" + file_path)

#___Admin_________________

def open_admin_login_window():

    login_window = tk.Toplevel(root)       
    login_window.title("ورود ادمین")
    login_window.geometry("300x150")
    login_window.configure(bg=current_bg_color)

    tk.Label(login_window, text="رمز عبور ادمین را وارد کنید:", bg=current_bg_color).pack(pady=10)

    password_entry = tk.Entry(login_window, show="*")   
    password_entry.pack(pady=5)
    password_entry.focus()                            

    def check_password():
       
        if password_entry.get() == admin_password:
            login_window.destroy()           
            open_admin_panel_window()           
        else:
            messagebox.showerror("خطا", "رمز عبور اشتباه است.")

    tk.Button(login_window, text="ورود", command=check_password).pack(pady=10)


def open_admin_panel_window():
 

    admin_window = tk.Toplevel(root)
    admin_window.title("پنل مدیریت محصولات")
    admin_window.geometry("600x450")
    admin_window.configure(bg=current_bg_color)

    tk.Label(admin_window, text="مدیریت محصولات شعبه: " + current_branch_name,
             bg=current_bg_color, font=("Tahoma", 11, "bold")).pack(pady=10)

   
    admin_listbox = tk.Listbox(admin_window, width=70, height=10)
    admin_listbox.pack(pady=5)

  
    admin_product_names = []

    def reload_admin_list():
        
        admin_listbox.delete(0, tk.END)
        admin_product_names.clear()
        products = get_current_products()
        for product_name in products:
            info = products[product_name]
            admin_listbox.insert(
                tk.END,
                product_name + "  |  قیمت: " + format_price(info["price"]) + "  |  موجودی: " + str(info["qty"])
            )
            admin_product_names.append(product_name)

    reload_admin_list()

   
    form_frame = tk.Frame(admin_window, bg=current_bg_color)
    form_frame.pack(pady=10)

    tk.Label(form_frame, text="نام محصول:", bg=current_bg_color).grid(row=0, column=1, padx=5, pady=3)
    name_entry = tk.Entry(form_frame, width=25)
    name_entry.grid(row=0, column=0, padx=5, pady=3)

    tk.Label(form_frame, text="قیمت:", bg=current_bg_color).grid(row=1, column=1, padx=5, pady=3)
    price_entry = tk.Entry(form_frame, width=25)
    price_entry.grid(row=1, column=0, padx=5, pady=3)

    tk.Label(form_frame, text="تعداد موجودی:", bg=current_bg_color).grid(row=2, column=1, padx=5, pady=3)
    qty_admin_spinbox = tk.Spinbox(form_frame, from_=0, to=100000, width=23)
    qty_admin_spinbox.grid(row=2, column=0, padx=5, pady=3)

    def on_admin_item_selected(event):
       
        selected = admin_listbox.curselection()
        if not selected:
            return
        product_name = admin_product_names[selected[0]]
        info = get_current_products()[product_name]

        name_entry.delete(0, tk.END)
        name_entry.insert(0, product_name)

        price_entry.delete(0, tk.END)
        price_entry.insert(0, str(info["price"]))

        qty_admin_spinbox.delete(0, tk.END)
        qty_admin_spinbox.insert(0, str(info["qty"]))

    admin_listbox.bind("<<ListboxSelect>>", on_admin_item_selected) 

    def add_or_update_product():
      
        name = name_entry.get().strip()
        if name == "":
            messagebox.showerror("خطا", "نام محصول نباید خالی باشد.")
            return

        try:
            price = int(price_entry.get())
            qty = int(qty_admin_spinbox.get())
        except ValueError:
            messagebox.showerror("خطا", "قیمت و موجودی باید عدد باشند.")
            return

        get_current_products()[name] = {"price": price, "qty": qty}   
        reload_admin_list()       
        refresh_product_list()    
        messagebox.showinfo("موفقیت", "محصول ذخیره شد.")

    def delete_selected_product():
      
        selected = admin_listbox.curselection()
        if not selected:
            messagebox.showwarning("هشدار", "یک محصول را برای حذف انتخاب کنید.")
            return

        product_name = admin_product_names[selected[0]]
        answer = messagebox.askyesno("حذف محصول", "آیا از حذف «" + product_name + "» مطمئن هستید؟")
        if answer:
            del get_current_products()[product_name]  
            reload_admin_list()
            refresh_product_list()

  
    button_frame = tk.Frame(admin_window, bg=current_bg_color)
    button_frame.pack(pady=10)

    tk.Button(button_frame, text="افزودن / ویرایش محصول", command=add_or_update_product,
              bg="#27ae60", fg="white").pack(side=tk.LEFT, padx=5)

    tk.Button(button_frame, text="حذف محصول انتخابی", command=delete_selected_product,
              bg="#e74c3c", fg="white").pack(side=tk.LEFT, padx=5)
    
#___Color Chooser_________________

def open_settings_window():

    settings_window = tk.Toplevel(root)
    settings_window.title("تنظیمات")
    settings_window.geometry("300x200")
    settings_window.configure(bg=current_bg_color)

    tk.Label(settings_window, text="تنظیمات ظاهری برنامه", bg=current_bg_color,
             font=("Tahoma", 11, "bold")).pack(pady=10)

    def choose_new_color():
      
        color_result = colorchooser.askcolor(title="انتخاب رنگ پس‌زمینه")

        if color_result[1] is not None:         
            new_color = color_result[1]             
            apply_background_color(new_color)        
            settings_window.configure(bg=new_color)    

    tk.Button(settings_window, text="انتخاب رنگ پس‌زمینه", command=choose_new_color,
              bg="#8e44ad", fg="white").pack(pady=10)

    tk.Button(settings_window, text="بستن", command=settings_window.destroy).pack(pady=10)


def apply_background_color(new_color):
   
    global current_bg_color
    current_bg_color = new_color       

    root.configure(bg=new_color)         

   
    products_frame.config(bg=new_color)
    cart_frame.config(bg=new_color)
    top_frame.config(bg=new_color)
    address_label.config(bg=new_color)
    status_label.config(bg=new_color)
    total_label.config(bg=new_color)



#__________________________________________________________________________________________________________
#____Menubar ______________________________________________________________________________________________

menu_bar = tk.Menu(root)      

admin_menu = tk.Menu(menu_bar, tearoff=0)   
admin_menu.add_command(label="ورود به پنل ادمین", command=open_admin_login_window) 
menu_bar.add_cascade(label="مدیریت", menu=admin_menu)    

settings_menu = tk.Menu(menu_bar, tearoff=0)   
settings_menu.add_command(label="تنظیمات ظاهری", command=open_settings_window)
menu_bar.add_cascade(label="تنظیمات", menu=settings_menu)

root.config(menu=menu_bar)        


#_____Navbor____________________________________________________________________________________________________

top_frame = tk.Frame(root, bg="#2c3e50", height=60)   
top_frame.pack(side=tk.TOP, fill=tk.X)                


branch_name_label = tk.Label(
    top_frame, text=current_branch_name,  
    bg="#2c3e50", fg="white", font=("Tahoma", 10, "bold"), padx=8, pady=3
)
branch_name_label.pack(side=tk.RIGHT, padx=5)


branch_menubutton = tk.Menubutton(top_frame, text="تغییر شعبه ▾", relief=tk.RAISED, padx=6, pady=3)
branch_menubutton.pack(side=tk.LEFT, padx=5)

branch_dropdown_menu = tk.Menu(branch_menubutton, tearoff=0) 

for branch_key in branches: 
    branch_dropdown_menu.add_command(
        label=branch_key,
        command=lambda b=branch_key: change_branch(b)
    )

branch_menubutton.config(menu=branch_dropdown_menu) 

#_____Main______________________________________________________

main_paned_window = tk.PanedWindow(root, orient=tk.HORIZONTAL, sashwidth=6)  
main_paned_window.pack(fill=tk.BOTH, expand=True, padx=8, pady=8) 



#___RIGHT______________________

products_frame = tk.LabelFrame(main_paned_window, text="لیست محصولات", bg=current_bg_color, padx=8, pady=8, labelanchor="ne")
main_paned_window.add(products_frame, width=550)   

address_label = tk.Label(
    products_frame,
    text="آدرس: " + branches[current_branch_name]["address"],
    bg=current_bg_color
)
address_label.pack(fill=tk.X, pady=4)


search_frame = tk.Frame(products_frame, bg=current_bg_color)
search_frame.pack(fill=tk.X, pady=4)

tk.Label(search_frame, text= ": جستجو", bg=current_bg_color).pack(side=tk.RIGHT, padx=4)

search_entry = tk.Entry(search_frame)                         
search_entry.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=4)
search_entry.bind("<KeyRelease>", lambda event: refresh_product_list()) 


list_frame = tk.Frame(products_frame, bg=current_bg_color)
list_frame.pack(fill=tk.BOTH, expand=True, pady=6)

product_scrollbar = tk.Scrollbar(list_frame, orient=tk.VERTICAL)   
product_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

product_listbox = tk.Listbox(
    list_frame,
    yscrollcommand=product_scrollbar.set   
)
product_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

product_scrollbar.config(command=product_listbox.yview)   

product_listbox.bind("<<ListboxSelect>>", on_product_selected)   


product_detail_message = tk.Message(
    products_frame, text="یک محصول را انتخاب کنید.", bg="#ecf0f1", width=500
)
product_detail_message.pack(fill=tk.X, pady=6)


add_to_cart_frame = tk.Frame(products_frame, bg=current_bg_color)
add_to_cart_frame.pack(fill=tk.X, pady=4)

tk.Label(add_to_cart_frame, text=" : تعداد", bg=current_bg_color).pack(side=tk.RIGHT, padx=4)

qty_spinbox = tk.Spinbox(add_to_cart_frame, from_=1, to=999, width=6) 
qty_spinbox.pack(side=tk.RIGHT, padx=4)

tk.Button(
    add_to_cart_frame, text="افزودن به سبد خرید", command=add_to_cart, bg="#063D1D", fg="white", 
).pack(side=tk.LEFT, padx=4)



#___LEFT______________________

cart_frame = tk.LabelFrame(main_paned_window, text="سبد خرید", bg=current_bg_color, padx=8, pady=8, labelanchor="ne")
main_paned_window.add(cart_frame, width=400)  


cart_text_frame = tk.Frame(cart_frame, bg=current_bg_color)
cart_text_frame.pack(fill=tk.BOTH, expand=True, pady=4)

cart_scrollbar = tk.Scrollbar(cart_text_frame)
cart_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

cart_textbox = tk.Text(cart_text_frame, height=10, yscrollcommand=cart_scrollbar.set, state=tk.DISABLED)
cart_textbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

cart_scrollbar.config(command=cart_textbox.yview)

tk.Button(cart_frame, text="پاک کردن سبد خرید", command=clear_cart, bg="#7f8c8d", fg="white").pack(
    fill=tk.X, pady=4
)

discount_options_frame = tk.LabelFrame(cart_frame, text="گزینه‌های تخفیف", bg=current_bg_color,  labelanchor="ne")
discount_options_frame.pack(fill=tk.X, pady=6)

member_checkbox_var = tk.BooleanVar(value=False)   

member_checkbox = tk.Checkbutton(
    discount_options_frame, text="عضو باشگاه مشتریان (۵٪ تخفیف)",
    variable=member_checkbox_var, bg=current_bg_color,
    command=lambda: refresh_cart_view(), 
    # command=refresh_cart_view,
    justify="right"
)
# member_checkbox.pack(anchor="w")
member_checkbox.pack(anchor="e")

tk.Label(cart_frame, text=":تخفیف ویژه دستی", bg=current_bg_color).pack(anchor="e", pady=(8, 0))

discount_scale = tk.Scale(
    cart_frame, from_=0, to=50, orient=tk.HORIZONTAL, bg=current_bg_color,
    command=lambda value: refresh_cart_view()  
)
discount_scale.pack(fill=tk.X)


payment_frame = tk.LabelFrame(cart_frame, text="روش پرداخت", bg=current_bg_color, labelanchor="ne")
payment_frame.pack(fill=tk.X, pady=8)

payment_method_var = tk.StringVar(value="cash")   

tk.Radiobutton(
    payment_frame, text="نقدی", variable=payment_method_var, value="cash",
    bg=current_bg_color, command=on_payment_method_changed
).pack(anchor="w")

tk.Radiobutton(
    payment_frame, text="کارت بانکی", variable=payment_method_var, value="card",
    bg=current_bg_color, command=on_payment_method_changed
).pack(anchor="w")


card_frame = tk.Frame(payment_frame, bg=current_bg_color)

tk.Label(card_frame, text=" : شماره کارت ", bg=current_bg_color).pack(side=tk.RIGHT, padx=4)

card_entry = tk.Entry(card_frame, width=20)
card_entry.pack(side=tk.RIGHT, padx=4)
card_entry.bind("<KeyRelease>", detect_bank_from_card)  

bank_name_label = tk.Label(card_frame, text="بانک: ---", bg=current_bg_color, fg="blue")
bank_name_label.pack(side=tk.LEFT, padx=4)


total_label = tk.Label(cart_frame, text="جمع کل: ۰ تومان", bg=current_bg_color, font=("Tahoma", 12, "bold"), fg="red")
total_label.pack(fill=tk.X, pady=10)

tk.Button(
    cart_frame, text="ثبت نهایی خرید و صدور رسید", command=finalize_purchase, bg="#2980b9", fg="white"
).pack(fill=tk.X, pady=4)



#_________________________________________________________________________________________________________________________

status_label = tk.Label(root, text="آماده به کار", bd=1, relief=tk.SUNKEN, anchor="e", bg=current_bg_color)
status_label.pack(side=tk.BOTTOM, fill=tk.X)  

#__________________________________________________________________________________________________________________________

refresh_product_list()   
refresh_cart_view()     

root.mainloop()